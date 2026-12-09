# SPDX-License-Identifier: MIT
"""64-Maze Blitz: fastest Python maze solver.

Reads the single batch file in /input and writes one answer per maze to
/output/<id>.out, as the brief requires. Standard input/output are unused.

Method: bit-parallel breadth-first search. Each maze becomes one big
integer bitmask (open cells = 1 bits, walls and the newline at each row
end = 0 bits, so the newline column stops left/right wrap-around).
Expanding a whole BFS layer is then four shifts and an AND, all executed
in C, instead of a Python-level loop over every cell. Tree-like mazes
(perfect/serpentine/spiral, average open-cell degree under 2.12, counted
with two more bitmask operations) can need thousands of layers, so those
fall back to a classic per-cell BFS over a wall-padded bytearray.
"""

from os import listdir

# '.'/'S'/'E' are open (1); '#' and the row-ending newline are walls (0).
_TABLE = bytes.maketrans(b".SE#\n", b"11100")
# For the classic search: turn each row-ending newline into a wall cell.
_WALL_TABLE = bytes.maketrans(b"\n", b"#")


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()

    table = _TABLE
    answers = []
    append = answers.append

    pos = data.find(b"\n") + 1
    total = int(data[: pos - 1])
    for _ in range(total):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1 : nl])
        pos = nl + 1
        stride = cols + 1  # row width including its newline wall column
        end = pos + rows * stride
        seg = data[pos:end]
        pos = end

        open_mask = int(seg.translate(table), 2)
        open_count = open_mask.bit_count()
        edges = (open_mask & (open_mask >> 1)).bit_count() + (
            open_mask & (open_mask >> stride)
        ).bit_count()

        dist = 0
        answer = -1
        if edges * 50 < open_count * 53:
            # Tree-like maze (perfect/serpentine/spiral: average degree
            # under 2.12). The answer can be thousands of layers, so a
            # classic per-cell BFS over a wall-padded bytearray beats
            # thousands of big-integer layer expansions.
            grid = bytearray(b"#" * stride)
            grid += seg.translate(_WALL_TABLE)
            grid += b"#" * stride
            start = stride + seg.find(b"S")
            target_idx = stride + seg.find(b"E")
            grid[start] = 35  # '#': mark visited
            layer = [start]
            while layer:
                dist += 1
                nxt = []
                nxt_append = nxt.append
                for idx in layer:
                    n = idx - 1
                    if grid[n] != 35:
                        grid[n] = 35
                        nxt_append(n)
                    n = idx + 1
                    if grid[n] != 35:
                        grid[n] = 35
                        nxt_append(n)
                    n = idx - stride
                    if grid[n] != 35:
                        grid[n] = 35
                        nxt_append(n)
                    n = idx + stride
                    if grid[n] != 35:
                        grid[n] = 35
                        nxt_append(n)
                if target_idx in nxt:
                    answer = dist
                    break
                layer = nxt
        else:
            size = len(seg)
            # First character of seg is the most significant bit.
            frontier = 1 << (size - 1 - seg.find(b"S"))
            target = 1 << (size - 1 - seg.find(b"E"))
            unvisited = open_mask ^ frontier
            while frontier:
                frontier = (
                    (frontier << 1)
                    | (frontier >> 1)
                    | (frontier << stride)
                    | (frontier >> stride)
                ) & unvisited
                dist += 1
                if frontier & target:
                    answer = dist
                    break
                unvisited ^= frontier
        append(str(answer))

    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
