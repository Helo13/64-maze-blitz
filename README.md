# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Helo13/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Helo13/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

For each maze in a batch, print the fewest steps from `S` to `E`, or `-1`
if `E` cannot be reached. The program reads the batch from the only file
in `/input/` and writes one answer per line to the matching file in
`/output/`.

## How it works

The main search is a bidirectional breadth-first search where each
frontier is a single Python big integer: one bit per cell, row-major with
stride `C + 1` so the newline column acts as a wall and horizontal shifts
can never wrap around an edge. Expanding a frontier by one step is four
shifts and an AND against the unreached open cells — all done in C. The
two sides expand alternately, and the first time a new frontier meets
cells the other side has already reached, the sum of the two depths is
the shortest distance. This also settles unreachable mazes quickly when
one side is shut inside a small pocket: that side's frontier empties
after a few expansions instead of searching the whole grid.

Long one-cell corridors (serpentine and perfect mazes) are the bitset
search's weak spot, because it pays one big-int expansion per step of a
very long path. So the expansion budget depends on wall density: if a
dense maze has not finished within its budget, the solver falls back to
a plain flat-grid BFS with visited cells marked in a `bytearray`.

Two shortcuts run before either search: adjacent `S`/`E` answers `1`,
and a boxed-in `S` or `E` answers `-1`.

## Run

```sh
python3 main.py            # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt
```

Python 3 standard library only.
