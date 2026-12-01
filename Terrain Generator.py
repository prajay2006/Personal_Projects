import random
import subprocess
from collections import deque

FREE, WALL, PATH = "*", "#", "o"


def neighbours(x, y, w, h):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h:
            yield nx, ny


def carve_path(grid, rng, start, end):
    w, h = len(grid[0]), len(grid)
    x, y = start
    grid[y][x] = FREE
    for _ in range(w * h * 20):
        if (x, y) == end:
            return
        if rng.random() < 0.6:
            options = [
                (nx, ny)
                for nx, ny in neighbours(x, y, w, h)
                if abs(nx - end[0]) + abs(ny - end[1]) < abs(x - end[0]) + abs(y - end[1])
            ]
        else:
            options = list(neighbours(x, y, w, h))
        x, y = rng.choice(options)
        grid[y][x] = FREE
    x, y = start
    while x != end[0]:
        x += 1 if end[0] > x else -1
        grid[y][x] = FREE
    while y != end[1]:
        y += 1 if end[1] > y else -1
        grid[y][x] = FREE


def reachable(grid, start):
    w, h = len(grid[0]), len(grid)
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for nx, ny in neighbours(x, y, w, h):
            if grid[ny][nx] != WALL and (nx, ny) not in seen:
                seen.add((nx, ny))
                queue.append((nx, ny))
    return seen


def make_grid(w, h, wall_chance=0.35, seed=None):
    rng = random.Random(seed)
    grid = [[WALL if rng.random() < wall_chance else FREE for _ in range(w)] for _ in range(h)]
    start, end = (0, 0), (w - 1, h - 1)
    carve_path(grid, rng, start, end)
    connected = reachable(grid, start)
    for y in range(h):
        for x in range(w):
            if grid[y][x] == FREE and (x, y) not in connected:
                grid[y][x] = WALL
    return grid, start, end


def bfs(grid, start, end):
    w, h = len(grid[0]), len(grid)
    came_from = {start: None}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        if cur == end:
            path = []
            while cur is not None:
                path.append(cur)
                cur = came_from[cur]
            return path[::-1]
        for nxt in neighbours(*cur, w, h):
            if grid[nxt[1]][nxt[0]] != WALL and nxt not in came_from:
                came_from[nxt] = cur
                queue.append(nxt)
    return None


def show(grid, path=None):
    out = [row[:] for row in grid]
    for x, y in path or []:
        out[y][x] = PATH
    terrain_str = "\n".join("".join(row) for row in out)
    print(terrain_str)
    return terrain_str


def copy_to_clipboard(text):
    subprocess.run("clip.exe", input=text.encode("utf-8"), check=True)


if __name__ == "__main__":
    NUM_MAPS = 1
    for n in range(1, NUM_MAPS + 1):
        seed = random.randrange(1_000_000)
        grid, start, end = make_grid(40, 15, wall_chance=0.4, seed=seed)
        terrain = show(grid)
        copy_to_clipboard(terrain)
        print(f"Map {n} (seed {seed}): minimum steps = {len(bfs(grid, start, end)) - 1} [Copied!]")
