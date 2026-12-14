import os


def max_clique(adj, n):
    # Tomita MCS branch and bound on bitsets; adj[v] excludes v.
    best = [0]
    # greedy initial clique
    cand = (1 << n) - 1
    size = 0
    while cand:
        v = (cand & -cand).bit_length() - 1
        size += 1
        cand &= adj[v]
    best[0] = size

    def expand(cand, depth):
        # greedy coloring of cand -> vertex list + color bounds
        verts = []
        bounds = []
        p = cand
        color = 0
        while p:
            color += 1
            avail = p
            while avail:
                low = avail & -avail
                v = low.bit_length() - 1
                verts.append(v)
                bounds.append(color)
                p &= ~low
                avail &= ~low
                avail &= ~adj[v]
        for i in range(len(verts) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = verts[i]
            new_cand = cand & adj[v]
            if new_cand:
                expand(new_cand, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            cand &= ~(1 << v)

    expand((1 << n) - 1, 0)
    return best[0]


def solve_graph(n, edges):
    if not edges:
        return 0
    # complement adjacency (for max independent set = max clique)
    adj = [((1 << n) - 1) ^ (1 << v) for v in range(n)]
    deg = [0] * n
    for u, v in edges:
        adj[u] &= ~(1 << v)
        adj[v] &= ~(1 << u)
        deg[u] += 1
        deg[v] += 1
    # isolated vertices are always in some MIS: remove them
    alive = [v for v in range(n) if deg[v] > 0]
    iso = n - len(alive)
    if not alive:
        return 0
    remap = {v: i for i, v in enumerate(alive)}
    sub = []
    for v in alive:
        mask = 0
        a = adj[v]
        for w in alive:
            if (a >> w) & 1:
                mask |= 1 << remap[w]
        sub.append(mask)
    mis = iso + max_clique(sub, len(alive))
    return n - mis


def main():
    names = os.listdir('/input')
    data = open('/input/' + names[0], 'rb').read().split()
    it = iter(data)
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it)); m = int(next(it))
        edges = [(int(next(it)), int(next(it))) for _ in range(m)]
        out.append(str(solve_graph(n, edges)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + names[0][:-3] + '.out', 'w') as f:
        f.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
