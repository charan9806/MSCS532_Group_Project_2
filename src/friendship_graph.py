"""
Module: friendship_graph.py
Phase 3 — Optimized graph with deque-based BFS and optional result caching.
Changes from Phase 2:
  - Replaced list-based queue (pop(0) is O(n)) with collections.deque (popleft is O(1))
  - Added optional BFS result caching with automatic invalidation on graph changes
  - Used direct adjacency_list access in BFS hot path instead of get_friends() method calls
"""

from collections import deque


class FriendshipGraph:
    """
    Represents a social network as an undirected graph.
    Each node is a user_id string, and each edge is a mutual friendship.
    Internally uses a dictionary of sets as the adjacency list.
    """

    def __init__(self, enable_cache=False):
        self.adjacency_list = {}
        self._enable_cache = enable_cache
        self._suggestion_cache = {}

    def _invalidate_cache(self):
        """Clear the suggestion cache whenever the graph structure changes."""
        if self._enable_cache:
            self._suggestion_cache.clear()

    def add_user(self, user_id):
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError(f"user_id must be a non-empty string, got: {repr(user_id)}")
        if user_id not in self.adjacency_list:
            self.adjacency_list[user_id] = set()
            self._invalidate_cache()

    def remove_user(self, user_id):
        if user_id not in self.adjacency_list:
            raise KeyError(f"User '{user_id}' does not exist in the network.")
        for friend in self.adjacency_list[user_id]:
            self.adjacency_list[friend].discard(user_id)
        del self.adjacency_list[user_id]
        self._invalidate_cache()

    def add_friendship(self, user1, user2):
        if user1 == user2:
            raise ValueError("A user cannot be friends with themselves.")
        self.add_user(user1)
        self.add_user(user2)
        self.adjacency_list[user1].add(user2)
        self.adjacency_list[user2].add(user1)
        self._invalidate_cache()

    def remove_friendship(self, user1, user2):
        if user1 not in self.adjacency_list:
            raise KeyError(f"User '{user1}' does not exist.")
        if user2 not in self.adjacency_list:
            raise KeyError(f"User '{user2}' does not exist.")
        if user2 not in self.adjacency_list[user1]:
            raise ValueError(f"No friendship exists between '{user1}' and '{user2}'.")
        self.adjacency_list[user1].discard(user2)
        self.adjacency_list[user2].discard(user1)
        self._invalidate_cache()

    def get_friends(self, user_id):
        return self.adjacency_list.get(user_id, set())

    def get_user_count(self):
        return len(self.adjacency_list)

    def get_edge_count(self):
        total = sum(len(friends) for friends in self.adjacency_list.values())
        return total // 2

    def has_user(self, user_id):
        return user_id in self.adjacency_list

    def get_mutual_friend_count(self, user1, user2):
        friends1 = self.get_friends(user1)
        friends2 = self.get_friends(user2)
        return len(friends1 & friends2)

    def get_mutual_friends(self, user1, user2):
        friends1 = self.get_friends(user1)
        friends2 = self.get_friends(user2)
        return friends1 & friends2

    def bfs_friend_suggestions(self, user_id, max_depth=2):
        """
        BFS using collections.deque for O(1) popleft instead of list.pop(0).
        Returns {suggested_user: mutual_friend_count}.
        Optionally caches results when enable_cache is True.
        """
        if user_id not in self.adjacency_list:
            return {}

        if self._enable_cache and user_id in self._suggestion_cache:
            return self._suggestion_cache[user_id].copy()

        direct_friends = self.adjacency_list[user_id]
        if not direct_friends:
            return {}

        visited = {user_id}
        queue = deque()
        queue.append((user_id, 0))
        suggestions = {}

        while queue:
            current_user, depth = queue.popleft()
            if depth >= max_depth:
                continue
            for neighbor in self.adjacency_list.get(current_user, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, depth + 1))
                    if neighbor not in direct_friends:
                        mutual_count = len(
                            direct_friends & self.adjacency_list.get(neighbor, set())
                        )
                        suggestions[neighbor] = mutual_count

        if self._enable_cache:
            self._suggestion_cache[user_id] = suggestions.copy()

        return suggestions

    def display_graph(self):
        print(f"\n--- Friendship Network ({self.get_user_count()} users, "
              f"{self.get_edge_count()} friendships) ---")
        for user in sorted(self.adjacency_list.keys()):
            friends = sorted(self.adjacency_list[user])
            print(f"  {user} -> [{', '.join(friends)}]")
        print()