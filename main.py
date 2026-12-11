import os
import sys

# Byte -> '0'/'1' for building an open-cell bitmask with int(..., 2):
# '#' (35) and '\n' (10) become 0; '.', 'S', 'E' become 1.
TRANS = b"0" * 36 + b"1" * 220


def plain(raw, w, s, e):
    """Layer BFS on a flat padded grid; visited cells are marked '#'."""
    start = s + w
    pad = b"#" * w
    grid = bytearray(pad + raw + pad)
    grid[start] = 35
    q = [start]
    ap = q.append
    head = 0
    dist = 0
    level_end = 1
    while head < len(q):
        p = q[head]
        head += 1
        qq = p - 1
        b = grid[qq]
        if b > 35:
            if b == 69:  # 'E'
                return dist + 1
            grid[qq] = 35
            ap(qq)
        qq = p + 1
        b = grid[qq]
        if b > 35:
            if b == 69:
                return dist + 1
            grid[qq] = 35
            ap(qq)
        qq = p - w
        b = grid[qq]
        if b > 35:
            if b == 69:
                return dist + 1
            grid[qq] = 35
            ap(qq)
        qq = p + w
        b = grid[qq]
        if b > 35:
            if b == 69:
                return dist + 1
            grid[qq] = 35
            ap(qq)
        if head == level_end:
            dist += 1
            level_end = len(q)
    return -1


def bitset(raw, w, s, e, manh, half_budget):
    """Bidirectional BFS where each frontier is one big int.

    Bit i of the mask is cell i (row-major, stride w = C + 1, so the
    newline column is a wall bit and left/right shifts cannot wrap).
    Expanding a frontier is four shifts and an AND, done in C.
    The two sides expand alternately; the first time a new frontier
    meets cells the other side has already reached, da + db is the
    shortest distance. Returns None if the expansion budget runs out
    (long one-cell corridors), so the caller can fall back to plain().
    """
    n = len(raw)
    open_mask = int(raw.translate(TRANS), 2)
    fa = 1 << (n - 1 - s)
    fb = 1 << (n - 1 - e)
    ua = open_mask ^ fa  # open cells not yet reached from S
    ub = open_mask ^ fb  # open cells not yet reached from E
    da = db = 0
    while True:
        if da > half_budget:
            return None
        nf = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & ua
        if not nf:
            return -1
        da += 1
        # nf meets E's visited set iff some bit of nf is not in ub.
        if da + db >= manh and nf & ub != nf:
            return da + db
        ua ^= nf
        fa = nf
        nf = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & ub
        if not nf:
            return -1
        db += 1
        if da + db >= manh and nf & ua != nf:
            return da + db
        ub ^= nf
        fb = nf


def solve(data):
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    append = out.append
    for _ in range(t):
        nl = data.find(b"\n", pos)
        sp = data.find(b" ", pos, nl)
        r = int(data[pos:sp])
        c = int(data[sp + 1:nl])
        pos = nl + 1
        w = c + 1
        size = r * w
        raw = data[pos:pos + size]
        pos += size
        s = raw.find(b"S")
        e = raw.find(b"E")
        sr, sc = divmod(s, w)
        er, ec = divmod(e, w)
        manh = abs(sr - er) + abs(sc - ec)
        if manh == 1:
            append("1")
            continue
        # S or E boxed in (no open neighbour) means unreachable.
        if not ((s >= w and raw[s - w] > 35) or raw[s - 1] > 35
                or raw[s + 1] > 35 or (s + w < size and raw[s + w] > 35)):
            append("-1")
            continue
        if not ((e >= w and raw[e - w] > 35) or raw[e - 1] > 35
                or raw[e + 1] > 35 or (e + w < size and raw[e + w] > 35)):
            append("-1")
            continue
        # Expansion budget by wall density: dense one-cell corridors
        # have very long paths, where plain BFS wins; open grids are
        # finished by the bitset search long before any budget.
        walls = raw.count(b"#")
        cells = r * c
        if walls * 200 >= 97 * cells:      # >= 48.5% walls
            half_budget = 80
        elif walls * 50 >= 23 * cells:     # >= 46% walls
            half_budget = 150
        elif walls * 50 >= 21 * cells:     # >= 42% walls
            half_budget = 350
        else:
            half_budget = 700
        ans = bitset(raw, w, s, e, manh, half_budget)
        if ans is None:
            ans = plain(raw, w, s, e)
        append(str(ans))
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) > 2:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        with open(sys.argv[2], "w") as f:
            f.write(solve(data))
        return
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()
