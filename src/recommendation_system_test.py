"""
Test Suite: test_recommendation_system.py
Integration tests, demonstration, and benchmarks for the full pipeline.
Run: python test_recommendation_system.py
"""

from friendship_graph import FriendshipGraph
from profile_store import UserProfile, HashTable
from suggestion_ranker import MaxHeap, rank_suggestions
from recommendation_system import FriendRecommendationSystem

import time
import random


def run_demonstration():
    """
    End-to-end demonstration of the friend recommendation system.
    Builds a 12-person network and walks through the full pipeline.
    """
    print("\n" + "=" * 60)
    print("  FRIEND RECOMMENDATION SYSTEM - PROOF OF CONCEPT DEMO")
    print("=" * 60)

    system = FriendRecommendationSystem()

    # --- Register users ---
    print("\n[Step 1] Registering 12 users...")
    users_data = [
        ("alice", "Alice Johnson", 28, ["photography", "hiking", "travel"]),
        ("bob", "Bob Smith", 32, ["gaming", "cooking", "music"]),
        ("charlie", "Charlie Davis", 25, ["music", "travel", "art"]),
        ("david", "David Lee", 29, ["sports", "reading", "gaming"]),
        ("eve", "Eve Martinez", 27, ["art", "gaming", "photography"]),
        ("frank", "Frank Miller", 31, ["cooking", "travel", "sports"]),
        ("grace", "Grace Wilson", 26, ["hiking", "music", "reading"]),
        ("henry", "Henry Taylor", 30, ["photography", "sports", "cooking"]),
        ("ivy", "Ivy Chen", 24, ["art", "music", "travel"]),
        ("jack", "Jack Robinson", 33, ["gaming", "hiking", "sports"]),
        ("kate", "Kate Anderson", 27, ["reading", "cooking", "art"]),
        ("leo", "Leo Patel", 29, ["music", "travel", "photography"]),
    ]

    for uid, name, age, interests in users_data:
        system.register_user(uid, name, age, interests)
    print(f"  Registered {len(users_data)} users successfully.")

    # --- Build friendships ---
    print("\n[Step 2] Building friendship connections...")
    friendships = [
        ("alice", "bob"), ("alice", "charlie"), ("alice", "david"),
        ("bob", "charlie"), ("bob", "eve"), ("bob", "frank"),
        ("charlie", "grace"), ("charlie", "ivy"),
        ("david", "eve"), ("david", "jack"),
        ("eve", "frank"), ("eve", "henry"),
        ("frank", "grace"), ("frank", "henry"),
        ("grace", "kate"), ("grace", "leo"),
        ("henry", "jack"), ("henry", "leo"),
        ("ivy", "kate"), ("ivy", "leo"),
        ("jack", "kate"),
    ]
    for u1, u2 in friendships:
        system.add_friendship(u1, u2)
    print(f"  Created {len(friendships)} friendships.")

    # --- Display network ---
    print("\n[Step 3] Current network state:")
    system.network.display_graph()

    # --- Show system stats ---
    stats = system.get_system_stats()
    print(f"  System stats: {stats['total_users']} users, "
          f"{stats['total_friendships']} friendships")
    print(f"  Hash table: capacity={stats['hash_table']['capacity']}, "
          f"load={stats['hash_table']['load_factor']}")

    # --- Generate recommendations ---
    target = "alice"
    print(f"\n[Step 4] Generating recommendations for '{target}'...")
    system.display_user_info(target)

    raw = system.network.bfs_friend_suggestions(target)
    print(f"\n  BFS found {len(raw)} candidates: {raw}")

    recommendations = system.get_recommendations(target, top_k=5)

    print(f"\n  {'=' * 46}")
    print(f"  'People You May Know' for {target.title()}")
    print(f"  {'=' * 46}")
    for i, rec in enumerate(recommendations, 1):
        print(f"  #{i}  {rec['name']}")
        print(f"      {rec['mutual_friends']} mutual friends")
        print(f"      Interests: {', '.join(rec['interests'])}")
    print()

    # --- Demonstrate deletion ---
    print("[Step 5] Demonstrating user removal...")
    print(f"  Removing 'eve' from the network...")
    system.remove_user("eve")
    print(f"  Network now has {system.network.get_user_count()} users")
    print(f"  Eve in profiles? {system.profiles.contains('eve')}")
    print(f"  Eve in graph? {system.network.has_user('eve')}")

    # Re-run recommendations after removal
    recommendations2 = system.get_recommendations(target, top_k=5)
    print(f"\n  Updated recommendations for {target.title()} (after removing Eve):")
    for i, rec in enumerate(recommendations2, 1):
        print(f"  #{i}  {rec['name']} ({rec['mutual_friends']} mutual)")


# ==============================================================
#  SYSTEM-LEVEL TEST SUITE
# ==============================================================

def run_system_tests():
    """Integration tests that exercise all three modules together."""
    print("\n" + "=" * 60)
    print("  SYSTEM INTEGRATION - TEST SUITE")
    print("=" * 60)
    passed = 0
    failed = 0

    # Test 1: Full pipeline produces correct top recommendation
    print("\nTest 1: Top recommendation is the user with most mutual friends")
    sys1 = FriendRecommendationSystem()
    sys1.register_user("a", "User A", 25, [])
    sys1.register_user("b", "User B", 26, [])
    sys1.register_user("c", "User C", 27, [])
    sys1.register_user("d", "User D", 28, [])
    sys1.add_friendship("a", "b")
    sys1.add_friendship("a", "c")
    sys1.add_friendship("b", "d")
    sys1.add_friendship("c", "d")
    recs = sys1.get_recommendations("a", top_k=3)
    if recs and recs[0]["user_id"] == "d" and recs[0]["mutual_friends"] == 2:
        print("  PASSED - d is top suggestion with 2 mutual friends")
        passed += 1
    else:
        print(f"  FAILED - got {recs}")
        failed += 1

    # Test 2: Recommendations for user with no friends
    print("\nTest 2: Recommendations for isolated user")
    sys1.register_user("loner", "Lonely Person", 30, [])
    recs = sys1.get_recommendations("loner")
    if recs == []:
        print("  PASSED - no recommendations for isolated user")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 3: Recommendations for nonexistent user
    print("\nTest 3: Recommendations for unregistered user")
    try:
        sys1.get_recommendations("ghost")
        print("  FAILED - should have raised KeyError")
        failed += 1
    except KeyError:
        print("  PASSED - KeyError raised")
        passed += 1

    # Test 4: Friendship between unregistered users
    print("\nTest 4: Friendship with unregistered user")
    try:
        sys1.add_friendship("a", "nobody")
        print("  FAILED - should have raised KeyError")
        failed += 1
    except KeyError:
        print("  PASSED - KeyError raised")
        passed += 1

    # Test 5: User removal cascades properly
    print("\nTest 5: User removal removes from both graph and hash table")
    sys2 = FriendRecommendationSystem()
    sys2.register_user("x", "User X", 25, [])
    sys2.register_user("y", "User Y", 26, [])
    sys2.add_friendship("x", "y")
    sys2.remove_user("y")
    if not sys2.profiles.contains("y") and not sys2.network.has_user("y"):
        if "y" not in sys2.network.get_friends("x"):
            print("  PASSED - y removed from profiles, graph, and x's friend list")
            passed += 1
        else:
            print("  FAILED - y still in x's friend list")
            failed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 6: Friendship removal updates recommendations
    print("\nTest 6: Removing a friendship changes recommendations")
    sys3 = FriendRecommendationSystem()
    for uid in ["a", "b", "c", "d"]:
        sys3.register_user(uid, f"User {uid}", 25, [])
    sys3.add_friendship("a", "b")
    sys3.add_friendship("a", "c")
    sys3.add_friendship("b", "d")
    sys3.add_friendship("c", "d")
    # d has 2 mutual friends with a
    recs_before = sys3.get_recommendations("a")
    sys3.remove_friendship("a", "c")
    recs_after = sys3.get_recommendations("a")
    # Now d should have only 1 mutual friend (b)
    d_after = next((r for r in recs_after if r["user_id"] == "d"), None)
    if d_after and d_after["mutual_friends"] == 1:
        print("  PASSED - mutual count updated after friendship removal")
        passed += 1
    else:
        print(f"  FAILED - got {d_after}")
        failed += 1

    # Test 7: Large network doesn't crash
    print("\nTest 7: System handles 1000 users without errors")
    sys4 = FriendRecommendationSystem()
    try:
        for i in range(1000):
            sys4.register_user(f"u{i}", f"User {i}", 20 + (i % 40), ["interest"])
        for i in range(1000):
            for _ in range(3):
                j = random.randint(0, 999)
                if i != j:
                    try:
                        sys4.add_friendship(f"u{i}", f"u{j}")
                    except (KeyError, ValueError):
                        pass
        recs = sys4.get_recommendations("u0", top_k=5)
        print(f"  PASSED - got {len(recs)} recommendations from 1000-user network")
        passed += 1
    except Exception as e:
        print(f"  FAILED - {e}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed


# ==============================================================
#  PERFORMANCE BENCHMARKS
# ==============================================================

def run_benchmarks():
    """Measure performance across different network sizes."""
    print("\n" + "=" * 60)
    print("  PERFORMANCE BENCHMARKS")
    print("=" * 60)

    test_sizes = [100, 500, 1000, 5000]

    for n in test_sizes:
        system = FriendRecommendationSystem()

        for i in range(n):
            system.register_user(
                f"user_{i}", f"User {i}", random.randint(18, 65),
                random.sample(["music", "art", "sports", "gaming",
                               "cooking", "travel", "reading", "hiking"], 3)
            )

        for i in range(n):
            num_friends = random.randint(3, min(8, n - 1))
            for _ in range(num_friends):
                j = random.randint(0, n - 1)
                if i != j:
                    try:
                        system.add_friendship(f"user_{i}", f"user_{j}")
                    except (KeyError, ValueError):
                        pass

        # Benchmark hash table lookup
        start = time.time()
        for _ in range(100):
            system.profiles.lookup(f"user_{random.randint(0, n-1)}")
        lookup_ms = (time.time() - start) / 100 * 1000

        # Benchmark BFS
        start = time.time()
        for _ in range(10):
            system.network.bfs_friend_suggestions(f"user_{random.randint(0, n-1)}")
        bfs_ms = (time.time() - start) / 10 * 1000

        # Benchmark full pipeline
        start = time.time()
        for _ in range(10):
            system.get_recommendations(f"user_{random.randint(0, n-1)}", top_k=5)
        pipeline_ms = (time.time() - start) / 10 * 1000

        print(f"\n  Network: {n} users, {system.network.get_edge_count()} edges")
        print(f"    Hash lookup:     {lookup_ms:.4f} ms avg")
        print(f"    BFS suggestions: {bfs_ms:.4f} ms avg")
        print(f"    Full pipeline:   {pipeline_ms:.4f} ms avg")


# ==============================================================
#  MAIN ENTRY POINT
# ==============================================================



if __name__ == "__main__":
    from friendship_graph_test import run_graph_tests
    from profile_store_test import run_hashtable_tests
    from suggestion_rank_test import run_heap_tests

    print("=" * 60)
    print("#  RUNNING ALL TEST SUITES")
    print("=" * 60)

    g_pass, g_fail = run_graph_tests()
    h_pass, h_fail = run_hashtable_tests()
    r_pass, r_fail = run_heap_tests()
    s_pass, s_fail = run_system_tests()

    total_pass = g_pass + h_pass + r_pass + s_pass
    total_fail = g_fail + h_fail + r_fail + s_fail
    sep = "=" * 60
    print(f"\n{sep}")
    print(f"#  ALL TESTS: {total_pass} passed, {total_fail} failed")
    print(f"{sep}")

    print("\n")
    run_demonstration()
    print("\n")
    run_benchmarks()