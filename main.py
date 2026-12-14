import os


def cover(adj, n):
    """Exact minimum vertex cover size via branch and bound on a bitmask.

    Reductions: isolated vertices drop out; a degree-1 vertex forces its
    neighbour into some optimal cover. Otherwise branch on a maximum
    degree vertex v: either v is in the cover, or v is out and every
    neighbour of v is in. Memoised on the remaining vertex mask.
    """
    memo = {}
    memo_get = memo.get

    def solve(mask, adj=adj, memo=memo, memo_get=memo_get):
        add = 0
        while mask:
            best_v = -1
            best_d = 1
            m = mask
            forced = -1
            while m:
                bit = m & -m
                v = bit.bit_length() - 1
                m ^= bit
                nb = adj[v] & mask
                d = nb.bit_count()
                if d == 0:
                    mask ^= bit
                elif d == 1:
                    forced = nb.bit_length() - 1
                    break
                elif d > best_d:
                    best_d = d
                    best_v = v
            if forced >= 0:
                add += 1
                mask &= ~(1 << forced)
                continue
            if not mask:
                break
            if best_v < 0:
                # Every remaining vertex has degree <= 1 and none is
                # isolated, so the rest is a matching.
                return add + mask.bit_count() // 2
            got = memo_get(mask)
            if got is not None:
                return add + got
            v = best_v
            nb = adj[v] & mask
            take = 1 + solve(mask ^ (1 << v))
            skip = nb.bit_count() + solve(mask & ~nb & ~(1 << v))
            ans = take if take < skip else skip
            memo[mask] = ans
            return add + ans
        return add

    return solve((1 << n) - 1)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [f for f in os.listdir(in_dir) if f.endswith(".in")][0]
    data = list(map(int, open(os.path.join(in_dir, name), "rb").read().split()))
    out = []
    i = 1
    for _ in range(data[0]):
        n, m = data[i], data[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u, v = data[i], data[i + 1]
            i += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover(adj, n)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-2] + "out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
