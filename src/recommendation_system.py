"""
Module: recommendation_system.py
Owner: Aashish Sapkota
Integration module that wires the graph, hash table, and max-heap
into a working friend recommendation pipeline.
"""

import time
import random
from friendship_graph import FriendshipGraph
from profile_store import HashTable, UserProfile
from suggestion_ranker import MaxHeap, rank_suggestions


class FriendRecommendationSystem:
    """
    Combines the three data structures into a unified recommendation engine:
    - HashTable for O(1) user profile lookups
    - FriendshipGraph for modeling connections and BFS traversal
    - MaxHeap (via rank_suggestions) for ranking results by mutual friends
    """

    def __init__(self):
        self.profiles = HashTable(initial_capacity=32)
        self.network = FriendshipGraph()

    def register_user(self, user_id, name, age, interests):
        """
        Register a new user in both the hash table and the graph.
        Raises ValueError if any field is invalid (caught by UserProfile).
        """
        profile = UserProfile(user_id, name, age, interests)
        self.profiles.insert(profile)
        self.network.add_user(user_id)

    def remove_user(self, user_id):
        """Remove a user from both the graph and the profile store."""
        self.network.remove_user(user_id)
        self.profiles.delete(user_id)

    def add_friendship(self, user1, user2):
        """
        Create a friendship between two users.
        Both must be registered in the profile store.
        """
        if not self.profiles.contains(user1):
            raise KeyError(f"User '{user1}' is not registered.")
        if not self.profiles.contains(user2):
            raise KeyError(f"User '{user2}' is not registered.")
        self.network.add_friendship(user1, user2)

    def remove_friendship(self, user1, user2):
        """Remove friendship connection between two users."""
        self.network.remove_friendship(user1, user2)

    def get_user_profile(self, user_id):
        """Retrieve a user's full profile from the hash table."""
        return self.profiles.lookup(user_id)

    def get_recommendations(self, user_id, top_k=5):
        """
        Full recommendation pipeline:
        1. BFS on graph to find friend-of-friend candidates
        2. Max-heap to rank by mutual friend count
        3. Hash table to attach profile details

        Returns a list of dicts with user info and mutual friend count.
        """
        if not self.profiles.contains(user_id):
            raise KeyError(f"User '{user_id}' is not registered.")

        # Stage 1: BFS finds candidates with mutual friend counts
        suggestions = self.network.bfs_friend_suggestions(user_id)

        if not suggestions:
            return []

        # Stage 2: Heap ranks candidates
        ranked = rank_suggestions(suggestions, top_k)

        # Stage 3: Attach profile details from hash table
        results = []
        for mutual_count, suggested_id in ranked:
            profile = self.profiles.lookup(suggested_id)
            results.append({
                "user_id": suggested_id,
                "name": profile.name if profile else suggested_id,
                "mutual_friends": mutual_count,
                "interests": profile.interests if profile else [],
            })

        return results

    def display_user_info(self, user_id):
        """Print a user's profile and current friend list."""
        profile = self.profiles.lookup(user_id)
        if not profile:
            print(f"User '{user_id}' not found.")
            return

        friends = self.network.get_friends(user_id)
        print(f"\n  Profile: {profile.name} (age {profile.age})")
        print(f"  Interests: {', '.join(profile.interests)}")
        print(f"  Friends ({len(friends)}): {', '.join(sorted(friends))}")

    def get_system_stats(self):
        """Return overall system statistics."""
        return {
            "total_users": self.network.get_user_count(),
            "total_friendships": self.network.get_edge_count(),
            "hash_table": self.profiles.get_stats(),
        }


# ==============================================================
#  DEMONSTRATION SCRIPT
# ==============================================================