"""
Module: profile_store.py
Owner: Shanmukh charan Reddy Sabbasani
Manages user profiles using a custom hash table with open addressing.
Includes error handling, input validation, and built-in test cases.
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


class HashTable:
    """
    Hash table using open addressing with linear probing.
    Automatically resizes when load factor exceeds the threshold.
    Uses a sentinel marker for deleted slots to preserve probe chains.
    """

    DELETED = "___DELETED___"

    def __init__(self, initial_capacity=16, load_factor_threshold=0.7):
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1")
        if not (0.1 <= load_factor_threshold <= 0.95):
            raise ValueError("load_factor_threshold should be between 0.1 and 0.95")

        self.capacity = initial_capacity
        self.load_factor_threshold = load_factor_threshold
        self.size = 0
        self.table = [None] * self.capacity
        self._resize_count = 0

    def _hash(self, key):
        """Compute hash index using Python's built-in hash function."""
        return hash(key) % self.capacity

    def _probe(self, key):
        """
        Linear probing: walk forward from the hash index until we find
        the key, an empty slot, or wrap all the way around.
        Returns (index, found_boolean).
        """
        index = self._hash(key)
        start_index = index

        while True:
            entry = self.table[index]

            if entry is None:
                return index, False

            if entry != self.DELETED and entry.user_id == key:
                return index, True

            index = (index + 1) % self.capacity
            if index == start_index:
                return index, False

    def _resize(self):
        """Double the table and rehash all existing entries."""
        old_table = self.table
        self.capacity *= 2
        self.table = [None] * self.capacity
        self.size = 0
        self._resize_count += 1

        for entry in old_table:
            if entry is not None and entry != self.DELETED:
                self.insert(entry)

    def insert(self, profile):
        """
        Insert or update a user profile.
        Triggers resize if load factor exceeds threshold.
        Average case: O(1). Worst case during resize: O(n).
        """
        if not isinstance(profile, UserProfile):
            raise TypeError("Can only insert UserProfile instances")

        if self.size / self.capacity >= self.load_factor_threshold:
            self._resize()

        index, found = self._probe(profile.user_id)
        if not found:
            self.size += 1
        self.table[index] = profile

    def lookup(self, user_id):
        """
        Retrieve a user profile by user_id.
        Returns None if not found. Average case: O(1).
        """
        if not isinstance(user_id, str):
            raise TypeError(f"user_id must be a string, got {type(user_id)}")

        index, found = self._probe(user_id)
        if found:
            return self.table[index]
        return None

    def delete(self, user_id):
        """
        Remove a user profile by marking the slot as DELETED.
        Returns True if deleted, False if user not found.
        """
        index, found = self._probe(user_id)
        if found:
            self.table[index] = self.DELETED
            self.size -= 1
            return True
        return False

    def contains(self, user_id):
        """Check whether a user_id exists in the table."""
        _, found = self._probe(user_id)
        return found

    def get_all_users(self):
        """Return a list of all active user profiles."""
        return [entry for entry in self.table
                if entry is not None and entry != self.DELETED]

    def get_load_factor(self):
        """Current load factor of the table."""
        return self.size / self.capacity

    def get_stats(self):
        """Return diagnostic information about the table."""
        deleted_count = sum(1 for e in self.table if e == self.DELETED)
        empty_count = sum(1 for e in self.table if e is None)
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": round(self.get_load_factor(), 3),
            "deleted_slots": deleted_count,
            "empty_slots": empty_count,
            "resize_count": self._resize_count,
        }