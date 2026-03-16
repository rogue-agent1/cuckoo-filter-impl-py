"""Cuckoo Filter — supports deletion unlike Bloom."""
import hashlib, random

class CuckooFilter:
    def __init__(self, capacity=1024, bucket_size=4, max_kicks=500):
        self.capacity = capacity
        self.bucket_size = bucket_size
        self.max_kicks = max_kicks
        self.buckets = [[] for _ in range(capacity)]
    def _fingerprint(self, item):
        return int(hashlib.md5(str(item).encode()).hexdigest()[:4], 16) or 1
    def _hash(self, item):
        return int(hashlib.sha256(str(item).encode()).hexdigest(), 16) % self.capacity
    def _alt_index(self, i, fp):
        return (i ^ int(hashlib.md5(str(fp).encode()).hexdigest(), 16)) % self.capacity
    def insert(self, item):
        fp = self._fingerprint(item)
        i1 = self._hash(item)
        i2 = self._alt_index(i1, fp)
        for i in (i1, i2):
            if len(self.buckets[i]) < self.bucket_size:
                self.buckets[i].append(fp); return True
        i = random.choice([i1, i2])
        for _ in range(self.max_kicks):
            j = random.randrange(len(self.buckets[i]))
            fp, self.buckets[i][j] = self.buckets[i][j], fp
            i = self._alt_index(i, fp)
            if len(self.buckets[i]) < self.bucket_size:
                self.buckets[i].append(fp); return True
        return False
    def __contains__(self, item):
        fp = self._fingerprint(item)
        i1 = self._hash(item)
        i2 = self._alt_index(i1, fp)
        return fp in self.buckets[i1] or fp in self.buckets[i2]
    def delete(self, item):
        fp = self._fingerprint(item)
        i1 = self._hash(item)
        i2 = self._alt_index(i1, fp)
        for i in (i1, i2):
            if fp in self.buckets[i]:
                self.buckets[i].remove(fp); return True
        return False

if __name__ == "__main__":
    cf = CuckooFilter(1024, 4)
    for i in range(500): cf.insert(f"item-{i}")
    assert all(f"item-{i}" in cf for i in range(500))
    cf.delete("item-0")
    assert "item-0" not in cf
    assert "item-1" in cf
    print("Cuckoo filter: insert, lookup, delete all working")
    print("All tests passed!")
