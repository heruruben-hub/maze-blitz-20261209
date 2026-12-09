# 64-Maze Blitz — Bitset BFS Solver

![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)
![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/heruruben-hub/maze-blitz-20261209/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/heruruben-hub/maze-blitz-20261209/reward.svg)

Fastest-Python entry for the make.fun bounty "64-Maze Blitz: Fastest
Python Solver Wins": for each maze in a batch, the fewest 4-directional
steps from `S` to `E`, or `-1` when unreachable.

## How it works

`main.py` (Python 3.13, standard library only) reads the single batch
file in `/input/<id>.in` and writes one answer per line to
`/output/<id>.out`.

Instead of a Python-level loop over cells, each maze is converted in C
(`bytes.translate` + `int(..., 2)`) into one big-integer bitmask: open
cells are 1 bits, walls and each row's trailing newline are 0 bits, so
the newline column also prevents left/right wrap-around. A whole BFS
layer then expands with four shifts and an AND against the unvisited
mask — all big-integer operations executed in C. The search stops the
layer the exit bit is reached, or reports `-1` when the frontier dies.
Tree-like mazes (perfect/serpentine/spiral corridors, average open-cell
degree under 2.12) can need thousands of layers, so those use a classic
per-cell BFS over a wall-padded `bytearray` instead.

## License

MIT — see [LICENSE](LICENSE).

---
Built for [make.fun](https://make.fun/r/kh6903y0) (referral code `kh6903y0`).
