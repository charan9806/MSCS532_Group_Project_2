"""
Module: recommendation_system.py
Phase 3 — Integration layer with weighted scoring and cache toggle.
Changes from Phase 2:
  - Added use_weighted flag to get_recommendations for interest-based ranking
  - Passes enable_cache through to the graph module
  - Hash table now uses double hashing internally (handled by profile_store)
"""

from friendship_graph import FriendshipGraph
from profile_store import HashTable, UserProfile
from suggestion_ranker import MaxHeap, rank_suggestions, rank_suggestions_weighted


class FriendRecommendationSystem:
    """
    Combines the three data structures into a unified recommendation engine.
    Phase 3 adds weighted scoring that factors in shared interests,
    optional BFS caching, and improved hash table performance.
    """

    def __init__(self, enable_cache=False):
        self.profiles = HashTable(initial_capacity=32)
        self.network = FriendshipGraph(enable_cache=enable_cache)
        self._enable_cache = enable_cache

    def register_user(self, user_id, name, age, interests):
        profile = UserProfile(user_id, name, age, interests)
        self.profiles.insert(profile)
        self.network.add_user(user_id)

    def remove_user(self, user_id):
        self.network.remove_user(user_id)
        self.profiles.delete(user_id)

    def add_friendship(self, user1, user2):
        if not self.profiles.contains(user1):
            raise KeyError(f"User '{user1}' is not registered.")
        if not self.profiles.contains(user2):
            raise KeyError(f"User '{user2}' is not registered.")
        self.network.add_friendship(user1, user2)

    def remove_friendship(self, user1, user2):
        self.network.remove_friendship(user1, user2)

    def get_user_profile(self, user_id):
        return self.profiles.lookup(user_id)

    def get_recommendations(self, user_id, top_k=5, use_weighted=False):
        """
        Full recommendation pipeline.
        When use_weighted=True, scores factor in shared interests
        alongside mutual friend count.
        """
        if not self.profiles.contains(user_id):
            raise KeyError(f"User '{user_id}' is not registered.")

        suggestions = self.network.bfs_friend_suggestions(user_id)
        if not suggestions:
            return []

        if use_weighted:
            user_profile = self.profiles.lookup(user_id)
            user_interests = user_profile.interests if user_profile else []
            ranked = rank_suggestions_weighted(
                suggestions, user_interests, self.profiles.lookup, top_k
            )
        else:
            ranked = rank_suggestions(suggestions, top_k)

        results = []
        for score, suggested_id in ranked:
            profile = self.profiles.lookup(suggested_id)
            if profile:
                mutual_count = self.network.get_mutual_friend_count(user_id, suggested_id)
                results.append({
                    "user_id": suggested_id,
                    "name": profile.name,
                    "mutual_friends": mutual_count,
                    "interests": profile.interests,
                    "score": score,
                })
        return results

    def display_user_info(self, user_id):
        profile = self.profiles.lookup(user_id)
        if not profile:
            print(f"User '{user_id}' not found.")
            return
        friends = self.network.get_friends(user_id)
        print(f"\n  Profile: {profile.name} (age {profile.age})")
        print(f"  Interests: {', '.join(profile.interests)}")
        print(f"  Friends ({len(friends)}): {', '.join(sorted(friends))}")

    def get_system_stats(self):
        return {
            "total_users": self.network.get_user_count(),
            "total_friendships": self.network.get_edge_count(),
            "hash_table": self.profiles.get_stats(),
            "cache_enabled": self._enable_cache,
        }