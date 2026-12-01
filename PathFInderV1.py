print("Paste your terrain below, then press Enter twice:")
T = []  # T[Y][X]

def inputt():
  while True:
    line = input()
    if line == "":
      break
    T.append(list(line))

def path_Finder(x, y, dH, dV):
  T[y][x] = "."  # Mark visited (Dont Revisit)

  # Reached the bottom-right corner, Start backtracking
  if x == dH - 1 and y == dV - 1:
    T[y][x] = "!" #(Marks Correct Path map end)
    return True
  print(f"Path Found({x},{y})")
#(AlL 4 direction search) - No revisiting .
  for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
    x_new = x + dx
    y_new = y + dy
    if 0 <= x_new < dH and 0 <= y_new < dV:
      if T[y_new][x_new] == "*":
        if path_Finder(x_new, y_new, dH, dV):
          T[y][x] = "!"  # Leave '!' on each step back
          return True

  return False  # Dead end

def StarFinder(T):
  if not T:
    return
  dH = len(T[0])   # Horizontal width (row 0 length)
  dV = len(T)      # Vertical height (number of rows)

  if T[0][0] == "*" and path_Finder(0, 0, dH, dV):
    print("Path found!")
  else:
    print("No path from (0,0) to bottom-right.")

inputt()
StarFinder(T)

for row in T:
  print("".join(row))