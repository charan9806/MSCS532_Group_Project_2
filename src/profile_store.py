"""
Module: profile_store.py
Phase 3 — Hash table with double hashing, prime table sizes, and probe tracking.
Changes from Phase 2:
  - Replaced linear probing with double hashing to reduce primary clustering
  - Table sizes are always prime to guarantee full table coverage with double hashing
  - Added probe-count tracking for performance analysis
"""


class UserProfile:
    """Container for user profile information."""

    def __init__(self, user_id, name, age, interests):
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError(f"user_id must be a non-empty string, got: {repr(user_id)}")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"name must be a non-empty string, got: {repr(name)}")
        if not isinstance(age, int) or age < 0 or age > 150:
            raise ValueError(f"age must be an integer between 0 and 150, got: {age}")
        if not isinstance(interests, list):
            raise ValueError("interests must be a list of strings")

        self.user_id = user_id
        self.name = name
        self.age = age
        self.interests = interests
        self.is_active = True

    def __repr__(self):
        return f"UserProfile('{self.name}', age={self.age}, interests={self.interests})"

    def __eq__(self, other):
        if not isinstance(other, UserProfile):
            return False
        return self.user_id == other.user_id


# Precomputed primes for table sizing, each roughly double the previous.
_PRIME_SIZES = [
    17, 37, 79, 163, 331, 673, 1361, 2729, 5471, 10949,
    21911, 43853, 87719, 175447, 350899, 701819, 1403641,
]


def _next_prime_capacity(current):
    """Return the smallest prime in the table larger than current."""
    for p in _PRIME_SIZES:
        if p > current:
            return p
    return current * 2 + 1


class HashTable:
    """
    Hash table using open addressing with double hashing.
    Phase 2 used linear probing which suffers from primary clustering.
    Double hashing spreads entries more evenly because the step size
    depends on the key itself, not just the initial hash position.
    """

    DELETED = "___DELETED___"

    def __init__(self, initial_capacity=16, load_factor_threshold=0.7):
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1")
        if not (0.1 <= load_factor_threshold <= 0.95):
            raise ValueError("load_factor_threshold should be between 0.1 and 0.95")

        self.capacity = _next_prime_capacity(initial_capacity - 1)
        self.load_factor_threshold = load_factor_threshold
        self.size = 0
        self.table = [None] * self.capacity
        self._resize_count = 0
        self._total_probes = 0
        self._total_operations = 0

    def _hash1(self, key):
        """Primary hash function."""
        return hash(key) % self.capacity

    def _hash2(self, key):
        """
        Secondary hash for the double hashing step size.
        Returns a value between 1 and capacity-1. Because the table
        size is prime, any step in that range will eventually visit
        every slot before cycling back to the start.
        """
        h = hash(key + "_secondary")
        step = 1 + (h % (self.capacity - 1))
        return step

    def _probe(self, key):
        """
        Double hashing: index = (h1 + i * h2) mod capacity.
        Returns (index, found_boolean). Tracks probe count.
        """
        index = self._hash1(key)
        step = self._hash2(key)
        start_index = index
        probes = 0

        while True:
            probes += 1
            entry = self.table[index]

            if entry is None:
                self._total_probes += probes
                self._total_operations += 1
                return index, False

            if entry != self.DELETED and entry.user_id == key:
                self._total_probes += probes
                self._total_operations += 1
                return index, True

            index = (index + step) % self.capacity
            if index == start_index:
                self._total_probes += probes
                self._total_operations += 1
                return index, False

    def _resize(self):
        """Grow to the next prime size and rehash all entries."""
        old_table = self.table
        self.capacity = _next_prime_capacity(self.capacity)
        self.table = [None] * self.capacity
        self.size = 0
        self._resize_count += 1

        for entry in old_table:
            if entry is not None and entry != self.DELETED:
                self.insert(entry)

    def insert(self, profile):
        if not isinstance(profile, UserProfile):
            raise TypeError("Can only insert UserProfile instances")
        if self.size / self.capacity >= self.load_factor_threshold:
            self._resize()
        index, found = self._probe(profile.user_id)
        if not found:
            self.size += 1
        self.table[index] = profile

    def lookup(self, user_id):
        if not isinstance(user_id, str):
            raise TypeError(f"user_id must be a string, got {type(user_id)}")
        index, found = self._probe(user_id)
        if found:
            return self.table[index]
        return None

    def delete(self, user_id):
        index, found = self._probe(user_id)
        if found:
            self.table[index] = self.DELETED
            self.size -= 1
            return True
        return False

    def contains(self, user_id):
        _, found = self._probe(user_id)
        return found

    def get_all_users(self):
        return [entry for entry in self.table
                if entry is not None and entry != self.DELETED]

    def get_load_factor(self):
        return self.size / self.capacity

    def get_avg_probes(self):
        """Average probes per operation — key metric for clustering analysis."""
        if self._total_operations == 0:
            return 0.0
        return self._total_probes / self._total_operations

    def reset_probe_counter(self):
        """Reset probe tracking for a fresh measurement window."""
        self._total_probes = 0
        self._total_operations = 0

    def get_stats(self):
        deleted_count = sum(1 for e in self.table if e == self.DELETED)
        empty_count = sum(1 for e in self.table if e is None)
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": round(self.get_load_factor(), 3),
            "deleted_slots": deleted_count,
            "empty_slots": empty_count,
            "resize_count": self._resize_count,
            "avg_probes": round(self.get_avg_probes(), 3),
        }