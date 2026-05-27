class SpatialHash:
    def __init__(self, cell_size: float):
        self._cell = cell_size
        self._buckets: dict[tuple[int, int], list] = {}

    def clear(self) -> None:
        self._buckets.clear()

    def _key(self, x: float, y: float) -> tuple[int, int]:
        return int(x // self._cell), int(y // self._cell)

    def insert(self, entity, x: float, y: float, r: float = 0.0) -> None:
        k0 = self._key(x - r, y - r)
        k1 = self._key(x + r, y + r)
        for cy in range(k0[1], k1[1] + 1):
            for cx in range(k0[0], k1[0] + 1):
                self._buckets.setdefault((cx, cy), []).append(entity)

    def query_radius(self, x: float, y: float, r: float) -> list:
        seen_ids = set()
        result = []
        k0 = self._key(x - r, y - r)
        k1 = self._key(x + r, y + r)
        for cy in range(k0[1], k1[1] + 1):
            for cx in range(k0[0], k1[0] + 1):
                bucket = self._buckets.get((cx, cy))
                if not bucket:
                    continue
                for e in bucket:
                    eid = id(e)
                    if eid in seen_ids:
                        continue
                    seen_ids.add(eid)
                    result.append(e)
        return result
