import os


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()

    # First line only, for the two answers that need no edge parsing at all.
    head = data[: data.index(b"\n")].split()
    n = int(head[0])
    m = int(head[1])

    if n == 1:
        answer = 0
    elif m < n - 1:
        answer = -1
    else:
        # Parse every integer. On large inputs the C JSON scanner beats
        # map(int, data.split()) by more than importing json costs; on
        # small inputs the import would dominate, so keep the plain path
        # there. The format is fixed: plain decimals, one space, LF ends.
        if len(data) > 262144:
            import json

            body = data[:-1] if data.endswith(b"\n") else data
            nums = json.loads(
                b"[" + body.translate(bytes.maketrans(b" \n", b",,")) + b"]"
            )
        else:
            nums = list(map(int, data.split()))

        # Pack each edge into one int: weight above both endpoints.
        # Sorting packed ints orders by weight (endpoint order only breaks
        # ties, which never changes the MST total), and unpacking is
        # shifts and masks. Everything below is a local: this loop is the
        # hot path, and local lookups are far cheaper than globals.
        s = n.bit_length()
        mask = (1 << s) - 1
        shift = 2 * s
        edges = [
            w << shift | u << s | v
            for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3])
        ]
        del nums, data

        if m > 6 * n:
            # Dense graph: Kruskal stops after a small fraction of the
            # edges, so heapify (linear, in C) and pop only what it
            # examines instead of sorting everything.
            from heapq import heapify, heappop

            heapify(edges)

            def stream():
                while edges:
                    yield heappop(edges)

            ordered = stream()
        else:
            edges.sort()
            ordered = edges

        # Kruskal with union by size and path halving, inlined: a find()
        # call per endpoint costs more than the loop body saves.
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for e in ordered:
            ru = (e >> s) & mask
            rv = e & mask
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += e >> shift
                taken += 1
                if taken == need:
                    break
        answer = total if taken == need else -1

    with open("/output/" + name[:-3] + ".out", "w") as f:
        f.write(str(answer) + "\n")


main()
