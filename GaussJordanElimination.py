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