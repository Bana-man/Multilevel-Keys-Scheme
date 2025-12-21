import numpy as np
import random
import os
from pathlib import Path

class GaussJordanElimination:
  def __init__(self, num_vars, modulo=None):
    self.num_vars = int(num_vars)
    self.coeffs = []  # augmented matrix rows: [a1, a2, ..., an, b]
    self.modulo = modulo  # Perform operations in modulo p arithmetic
    
  def mod_inverse(self, a, p):
    """Compute modular multiplicative inverse of a modulo p using Extended Euclidean Algorithm"""
    if p == 1:
      return 0
    # Extended Euclidean Algorithm
    def extended_gcd(a, b):
      if a == 0:
        return b, 0, 1
      gcd, x1, y1 = extended_gcd(b % a, a)
      x = y1 - (b // a) * x1
      y = x1
      return gcd, x, y
    
    a = a % p
    gcd, x, _ = extended_gcd(a, p)
    if gcd != 1:
      raise ValueError(f"Modular inverse does not exist for {a} mod {p}")
    return (x % p + p) % p

  def add_equation(self, coeff_row):
    if len(coeff_row) != self.num_vars + 1:
      raise ValueError(f"Equation must have {self.num_vars + 1} coefficients including constant term")
    # Store as integers for modular arithmetic or floats for regular arithmetic
    if self.modulo is not None:
      self.coeffs.append([int(c) % self.modulo for c in coeff_row])
    else:
      self.coeffs.append([float(c) for c in coeff_row])

  def print_system(self):
    # Display as augmented matrix [A|b]
    if self.modulo is not None:
      print(f"--- AUGMENTED MATRIX [A|b] (mod {self.modulo}) ---")
    else:
      print("--- AUGMENTED MATRIX [A|b] ---")
    
    if not self.coeffs:
      print("<empty system>")
      return "<empty system>"
    
    for row in self.coeffs:
      # Format coefficients and constant term
      if self.modulo is not None:
        coeff_part = "  ".join(f"{c:8d}" for c in row[:-1])
        const_part = f"{row[-1]:8d}"
      else:
        coeff_part = "  ".join(f"{c:8.8g}" for c in row[:-1])
        const_part = f"{row[-1]:8.8g}"
      print(f"[ {coeff_part} | {const_part} ]")
    return "augmented_matrix"

  def solve(self):
    if self.num_vars <= 0:
      raise ValueError("Number of variables must be positive")
    if len(self.coeffs) < self.num_vars:
      raise ValueError(f"System must have exactly {self.num_vars} equations; currently has {len(self.coeffs)}")

    # Deep copy augmented matrix
    a = [row[:] for row in self.coeffs]
    n = self.num_vars

    # Gauss-Jordan elimination to reduced row echelon form
    for col in range(n):
      # Find a pivot row with non-zero in current column
      pivot = None
      for r in range(col, n):
        if self.modulo is not None:
          if a[r][col] % self.modulo != 0:
            pivot = r
            break
        else:
          if abs(a[r][col]) > 1e-12:
            pivot = r
            break
      if pivot is None:
        raise ValueError("Singular matrix detected (no unique solution)")

      # Swap current row with pivot row if needed
      if pivot != col:
        a[col], a[pivot] = a[pivot], a[col]

      # Normalize pivot row
      piv = a[col][col]
      if self.modulo is not None:
        # Modular arithmetic: multiply by modular inverse
        piv_mod = piv % self.modulo
        if piv_mod == 0:
          raise ZeroDivisionError(f"Division by zero at pivot position ({col}, {col}). Matrix may be singular.")
        piv_inv = self.mod_inverse(piv_mod, self.modulo)
        a[col] = [(x * piv_inv) % self.modulo for x in a[col]]
      else:
        # Float arithmetic
        if abs(piv) < 1e-12:
          raise ZeroDivisionError(f"Division by zero at pivot position ({col}, {col}). Matrix may be singular or ill-conditioned.")
        a[col] = [x / piv for x in a[col]]

      # Eliminate current column from all other rows
      for r in range(n):
        if r == col:
          continue
        factor = a[r][col]
        if self.modulo is not None:
          # Modular arithmetic
          if factor % self.modulo != 0:
            a[r] = [(a[r][c] - factor * a[col][c]) % self.modulo for c in range(n + 1)]
        else:
          # Regular arithmetic
          if abs(factor) > 1e-12:
            a[r] = [a[r][c] - factor * a[col][c] for c in range(n + 1)]

    # Print ending matrix
    if self.modulo is not None:
      print(f"--- REDUCED ROW ECHELON FORM [A|b] (mod {self.modulo}) ---")
    else:
      print("--- REDUCED ROW ECHELON FORM [A|b] ---")
    for row in a:
      if self.modulo is not None:
        coeff_part = "  ".join(f"{c:8d}" for c in row[:-1])
        const_part = f"{row[-1]:8d}"
      else:
        coeff_part = "  ".join(f"{c:8.8g}" for c in row[:-1])
        const_part = f"{row[-1]:8.8g}"
      print(f"[ {coeff_part} | {const_part} ]")

    # Extract solutions from last column
    if self.modulo is not None:
      return [int(a[i][-1]) % self.modulo for i in range(n)]
    else:
      return [a[i][-1] for i in range(n)]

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
  

def __main__():
  try:
    print("Multilevel Keys Scheme Test")
    print("--------------------------")
    
    # Option: Generate or Reconstruct
    print("------ Schema Method ------")
    print("Option:")
    print("1. Generate Shares")
    print("2. Reconstruct Secret")
    
    try:
      choice = int(input("Enter choice (1 or 2): "))
      if choice not in [1, 2]:
        raise ValueError("Choice must be 1 or 2")
    except ValueError as e:
      print(f"Invalid input: {e}")
      return

    # Generate Shares
    if choice == 1:
      # Option: Manual Input or By File
      print("------ Schema Input Method ------")
      print("Option:")
      print("1. Manual Input")
      print("2. Input from File")
      try:
        sub_choice = int(input("Enter choice (1 or 2): "))
        if sub_choice not in [1, 2]:
          raise ValueError("Choice must be 1 or 2")
      except ValueError as e:
        print(f"Invalid input: {e}")
        return

      # Manual Input
      if sub_choice == 1:
        try:
          n = int(input("Enter total number of participants (n): "))
          t = int(input("Enter threshold for reconstruction (t): "))
          l = int(input("Enter number of levels (l): "))
          
          if n <= 0 or t <= 0 or l <= 0:
            raise ValueError("n, t, and l must be positive")
        except ValueError as e:
          print(f"Invalid input: {e}")
          return

        minim_arr = []
        assign_arr = []

        print("Enter minimum shares required at each level (from lower to upper):")
        try:
          for i in range(l):
            val = int(input(f"Level {i+1}: "))
            if val <= 0:
              raise ValueError(f"Minimum shares at level {i+1} must be positive")
            minim_arr.append(val)

          print("Enter number of generated keys at each level (from lower to upper):")
          for i in range(l):
            val = int(input(f"Level {i+1}: "))
            if val <= 0:
              raise ValueError(f"Number of keys at level {i+1} must be positive")
            assign_arr.append(val)
        except ValueError as e:
          print(f"Invalid input: {e}")
          return

      # Input from File
      elif sub_choice == 2:
        try:
          file_name = input("Enter schema file name: ")
          file_path = os.path.join("testcase", "schema", file_name)
          
          if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
          
          with open(file_path, 'r') as f:
            lines = f.readlines()
            if len(lines) < 5:
              raise ValueError("Schema file must have at least 5 lines")
            
            n = int(lines[0].strip())
            t = int(lines[1].strip())
            l = int(lines[2].strip())
            minim_arr = list(map(int, lines[3].strip().split()))
            assign_arr = list(map(int, lines[4].strip().split()))
            
            if n <= 0 or t <= 0 or l <= 0:
              raise ValueError("n, t, and l must be positive")
        except (FileNotFoundError, ValueError, IndexError) as e:
          print(f"Error reading schema file: {e}")
          return
        except Exception as e:
          print(f"Unexpected error reading file: {e}")
          return

      try:
        secret = int(input("Enter the secret to share (integer): "))
        if secret < 0:
          raise ValueError("Secret must be non-negative")
      except ValueError as e:
        print(f"Invalid secret: {e}")
        return

      try:
        skema = MultilevelKeysScheme(n, t, l, minim_arr, assign_arr)
        shares = skema.generate_shares(secret)
      except Exception as e:
        print(f"Error creating scheme or generating shares: {e}")
        return

      print("Generated Shares:")
      for share in shares:
        print(share)

      # Optionally write to file
      save_choice = input("Do you want to save the shares to a file? (y/n): ")
      if save_choice.lower() == 'y':
        try:
          file_name = input("Enter output file name: ")
          if not file_name:
            file_name = "generated_shares.txt"
          file_path = os.path.join("testcase", "keys", file_name)
          
          # Create directory if it doesn't exist
          Path(file_path).parent.mkdir(parents=True, exist_ok=True)
          
          with open(file_path, 'w') as f:
            for share in shares:
              f.write(f"{share[0]} {share[1]}\n")
          print(f"Shares saved to {file_path}")
        except Exception as e:
          print(f"Error saving shares to file: {e}")

    # Reconstruct Secret
    elif choice == 2:
      print("------ Schema Input Method ------")
      print("Option:")
      print("1. Manual Input")
      print("2. Input from File")

      try:
        sub_choice = int(input("Enter choice (1 or 2): "))
        if sub_choice not in [1, 2]:
          raise ValueError("Choice must be 1 or 2")
      except ValueError as e:
        print(f"Invalid input: {e}")
        return

      if sub_choice == 1:
        try:
          t = int(input("Enter threshold for reconstruction (t): "))
          l = int(input("Enter number of levels (l): "))
          minim_arr = []
          print("Enter minimum shares required at each level (from lower to upper):")
          for i in range(l):
            val = int(input(f"Level {i+1}: "))
            if val <= 0:
              raise ValueError(f"Minimum shares at level {i+1} must be positive")
            minim_arr.append(val)
          if t <= 0 or l <= 0:
            raise ValueError("Threshold and number of levels must be positive")
        except ValueError as e:
          print(f"Invalid threshold: {e}")
          return
        
      elif sub_choice == 2:
        try:
          file_name = input("Enter schema file name: ")
          file_path = os.path.join("testcase", "schema", file_name)
          
          if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
          
          with open(file_path, 'r') as f:
            lines = f.readlines()
            if len(lines) < 2:
              raise ValueError("Schema file must have at least 2 lines for t and l")
            
            t = int(lines[1].strip())
            l = int(lines[2].strip())
            minim_arr = list(map(int, lines[3].strip().split()))
            if t <= 0 or l <= 0:
              raise ValueError("Threshold and number of levels must be positive")
        except (FileNotFoundError, ValueError, IndexError) as e:
          print(f"Error reading schema file: {e}")
          return
        except Exception as e:
          print(f"Unexpected error reading file: {e}")
          return
      
      print("------ Shares Input Method ------")
      print("Option:")
      print("1. Manual Input")
      print("2. Input from File")
      try:
        sub_choice = int(input("Enter choice (1 or 2): "))
        if sub_choice not in [1, 2]:
          raise ValueError("Choice must be 1 or 2")
      except ValueError as e:
        print(f"Invalid input: {e}")
        return
        
      # Manual Input
      if sub_choice == 1:
        key_arr = []
        print("Enter the shares (x y) one per line. Type 'done' when finished:")
        while True:
          try:
            line = input()
            if line.lower() == 'done':
              break
            parts = line.split()
            if len(parts) != 2:
              print("Invalid format. Please enter two integers separated by space.")
              continue
            x, y = map(int, parts)
            key_arr.append((x, y))
          except ValueError:
            print("Invalid input. Please enter two integers.")
            continue

      # Input from File
      if sub_choice == 2:
        try:
          # Read keys file
          key_arr = []
          keys_file = input("Enter keys file name: ")
          keys_path = os.path.join("testcase", "keys", keys_file)
          
          if not os.path.exists(keys_path):
            raise FileNotFoundError(f"Keys file not found: {keys_path}")
          
          with open(keys_path, 'r') as f:
            lines = f.readlines()
            for i, line in enumerate(lines, 1):
              parts = line.strip().split()
              if len(parts) != 2:
                raise ValueError(f"Invalid format at line {i}: expected 2 values")
              x, y = map(int, parts)
              key_arr.append((x, y))
        except (FileNotFoundError, ValueError, IndexError) as e:
          print(f"Error reading files: {e}")
          return
        except Exception as e:
          print(f"Unexpected error: {e}")
          return

      try:
        skema = MultilevelKeysScheme(0, t, l, minim_arr, [], isReconstruct=True)  # n and l are not needed for reconstruction
        secret = skema.reconstruct_secret(key_arr)
        print(f"Reconstructed Secret: {secret}")
      except Exception as e:
        print(f"Error reconstructing secret: {e}")
        return
      
  except KeyboardInterrupt:
    print("\n\nOperation cancelled by user.")
  except Exception as e:
    print(f"\nUnexpected error: {e}")

if __name__ == "__main__":
  __main__()


# skema = MultilevelKeysScheme(10, 5, 2, [3,2], [5,5])
# res = skema.generate_shares(5)
# sec = skema.reconstruct_secret(res)
# print(int(sec))

# gauss = GaussJordanElimination(3)
# gauss.add_equation([2, 1, -1, 8])
# gauss.add_equation([-3, -1, 2, -11])
# gauss.add_equation([-2, 1, 2, -3])
# gauss.print_system()
# solution = gauss.solve()
# print("Solution:", solution)