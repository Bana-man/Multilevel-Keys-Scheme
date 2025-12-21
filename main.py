import os
from pathlib import Path
from MultiLevelKeysScheme import MultilevelKeysScheme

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