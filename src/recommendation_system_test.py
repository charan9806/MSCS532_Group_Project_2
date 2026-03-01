"""
Test Suite: test_recommendation_system.py
Integration tests, demonstration, Phase 2 vs Phase 3 benchmarks, and chart generation.
Run: python test_recommendation_system.py
"""

import time
import random
import os

from friendship_graph import FriendshipGraph
from profile_store import UserProfile, HashTable
from suggestion_ranker import MaxHeap, rank_suggestions, rank_suggestions_weighted
from recommendation_system import FriendRecommendationSystem


# ================================================================
#  PHASE 2 BASELINE IMPLEMENTATIONS (for comparison benchmarks)
# ================================================================

class Phase2Graph:
    """Phase 2 graph: BFS uses list with pop(0) which is O(n)."""
    def __init__(self):
        self.adjacency_list = {}

    def add_user(self, uid):
        if uid not in self.adjacency_list:
            self.adjacency_list[uid] = set()

    def add_friendship(self, u1, u2):
        self.add_user(u1)
        self.add_user(u2)
        self.adjacency_list[u1].add(u2)
        self.adjacency_list[u2].add(u1)

    def bfs_friend_suggestions(self, user_id, max_depth=2):
        if user_id not in self.adjacency_list:
            return {}
        direct = self.adjacency_list[user_id]
        if not direct:
            return {}
        visited = {user_id}
        queue = [(user_id, 0)]  # list-based queue
        suggestions = {}
        while queue:
            current, depth = queue.pop(0)  # O(n) pop from front
            if depth >= max_depth:
                continue
            for neighbor in self.adjacency_list.get(current, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, depth + 1))
                    if neighbor not in direct:
                        mutual = len(direct & self.adjacency_list.get(neighbor, set()))
                        suggestions[neighbor] = mutual
        return suggestions


class Phase2HashTable:
    """Phase 2 hash table: linear probing, power-of-2 sizes."""
    DELETED = "___DELETED___"

    def __init__(self, capacity=16, threshold=0.7):
        self.capacity = capacity
        self.threshold = threshold
        self.size = 0
        self.table = [None] * self.capacity

    def _hash(self, key):
        return hash(key) % self.capacity

    def _probe(self, key):
        idx = self._hash(key)
        start = idx
        while True:
            e = self.table[idx]
            if e is None:
                return idx, False
            if e != self.DELETED and e[0] == key:
                return idx, True
            idx = (idx + 1) % self.capacity
            if idx == start:
                return idx, False

    def _resize(self):
        old = self.table
        self.capacity *= 2
        self.table = [None] * self.capacity
        self.size = 0
        for e in old:
            if e is not None and e != self.DELETED:
                self.insert(e[0], e[1])

    def insert(self, key, val):
        if self.size / self.capacity >= self.threshold:
            self._resize()
        idx, found = self._probe(key)
        if not found:
            self.size += 1
        self.table[idx] = (key, val)

    def lookup(self, key):
        idx, found = self._probe(key)
        if found:
            return self.table[idx][1]
        return None


class Phase2Heap:
    """Phase 2 heap: one-at-a-time insertion (no Floyd's build)."""
    def __init__(self):
        self.heap = []

    def insert(self, priority, item):
        self.heap.append((priority, item))
        idx = len(self.heap) - 1
        while idx > 0:
            parent = (idx - 1) // 2
            if self.heap[idx][0] > self.heap[parent][0]:
                self.heap[idx], self.heap[parent] = self.heap[parent], self.heap[idx]
                idx = parent
            else:
                break

    def extract_max(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        top = self.heap[0]
        self.heap[0] = self.heap.pop()
        idx, size = 0, len(self.heap)
        while True:
            largest, l, r = idx, 2*idx+1, 2*idx+2
            if l < size and self.heap[l][0] > self.heap[largest][0]:
                largest = l
            if r < size and self.heap[r][0] > self.heap[largest][0]:
                largest = r
            if largest != idx:
                self.heap[idx], self.heap[largest] = self.heap[largest], self.heap[idx]
                idx = largest
            else:
                break
        return top


# ================================================================
#  DEMONSTRATION
# ================================================================

def run_demonstration():
    print("\n" + "=" * 60)
    print("  PHASE 3 - OPTIMIZED RECOMMENDATION DEMO")
    print("=" * 60)

    system = FriendRecommendationSystem(enable_cache=True)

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

    print(f"\n  Registered {len(users_data)} users, {len(friendships)} friendships.")

    print("\n  Recommendations for Alice (mutual friends only):")
    recs = system.get_recommendations("alice", top_k=5, use_weighted=False)
    for i, rec in enumerate(recs, 1):
        print(f"    #{i}  {rec['name']} — {rec['mutual_friends']} mutual, score={rec['score']}")

    print("\n  Recommendations for Alice (weighted: mutual + interests):")
    recs_w = system.get_recommendations("alice", top_k=5, use_weighted=True)
    for i, rec in enumerate(recs_w, 1):
        shared = len(set(["photography", "hiking", "travel"]) & set(rec["interests"]))
        print(f"    #{i}  {rec['name']} — {rec['mutual_friends']} mutual, "
              f"{shared} shared interests, score={rec['score']:.1f}")

    stats = system.get_system_stats()
    print(f"\n  Hash table: capacity={stats['hash_table']['capacity']}, "
          f"avg_probes={stats['hash_table']['avg_probes']}")


# ================================================================
#  SYSTEM INTEGRATION TESTS
# ================================================================

def run_system_tests():
    print("\n" + "=" * 60)
    print("  SYSTEM INTEGRATION - TEST SUITE")
    print("=" * 60)
    passed = 0
    failed = 0

    # Test 1: Full pipeline correctness
    print("\nTest 1: Top recommendation is user with most mutual friends")
    sys1 = FriendRecommendationSystem()
    for uid, name in [("a", "A"), ("b", "B"), ("c", "C"), ("d", "D"), ("e", "E")]:
        sys1.register_user(uid, name, 25, ["music"])
    sys1.add_friendship("a", "b")
    sys1.add_friendship("a", "c")
    sys1.add_friendship("b", "d")
    sys1.add_friendship("c", "d")
    sys1.add_friendship("b", "e")
    recs = sys1.get_recommendations("a", top_k=3)
    if recs and recs[0]["user_id"] == "d" and recs[0]["mutual_friends"] == 2:
        print("  PASSED - d is top with 2 mutual friends")
        passed += 1
    else:
        print(f"  FAILED - got {recs}")
        failed += 1

    # Test 2: Isolated user
    print("\nTest 2: User with no friends gets empty list")
    sys1.register_user("loner", "Loner", 30, [])
    recs = sys1.get_recommendations("loner")
    if recs == []:
        print("  PASSED")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 3: Nonexistent user
    print("\nTest 3: Nonexistent user raises KeyError")
    try:
        sys1.get_recommendations("ghost")
        print("  FAILED")
        failed += 1
    except KeyError:
        print("  PASSED")
        passed += 1

    # Test 4: Unregistered friendship
    print("\nTest 4: Friendship with unregistered user raises KeyError")
    try:
        sys1.add_friendship("a", "nobody")
        print("  FAILED")
        failed += 1
    except KeyError:
        print("  PASSED")
        passed += 1

    # Test 5: User removal cascades
    print("\nTest 5: User removal cascades through graph and hash table")
    sys2 = FriendRecommendationSystem()
    for uid in ["x", "y", "z"]:
        sys2.register_user(uid, uid.upper(), 25, [])
    sys2.add_friendship("x", "y")
    sys2.add_friendship("y", "z")
    sys2.remove_user("y")
    if (not sys2.network.has_user("y") and not sys2.profiles.contains("y")
            and "y" not in sys2.network.get_friends("x")):
        print("  PASSED")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 6: Friendship removal updates recommendations
    print("\nTest 6: Friendship removal updates mutual counts")
    sys3 = FriendRecommendationSystem()
    for uid in ["a", "b", "c", "d"]:
        sys3.register_user(uid, f"User {uid}", 25, [])
    sys3.add_friendship("a", "b")
    sys3.add_friendship("a", "c")
    sys3.add_friendship("b", "d")
    sys3.add_friendship("c", "d")
    sys3.remove_friendship("c", "d")
    recs = sys3.get_recommendations("a")
    d_rec = next((r for r in recs if r["user_id"] == "d"), None)
    if d_rec and d_rec["mutual_friends"] == 1:
        print("  PASSED")
        passed += 1
    else:
        print(f"  FAILED - got {d_rec}")
        failed += 1

    # Test 7: 1,000 user stress test
    print("\nTest 7: System handles 1,000 users")
    sys4 = FriendRecommendationSystem()
    try:
        for i in range(1000):
            sys4.register_user(f"u{i}", f"User {i}", 20+(i%40), ["a", "b"])
        for i in range(1000):
            for _ in range(3):
                j = random.randint(0, 999)
                if i != j:
                    try:
                        sys4.add_friendship(f"u{i}", f"u{j}")
                    except (KeyError, ValueError):
                        pass
        recs = sys4.get_recommendations("u0")
        print(f"  PASSED - got {len(recs)} recs from 1K network")
        passed += 1
    except Exception as e:
        print(f"  FAILED - {e}")
        failed += 1

    # Test 8 (Phase 3): Weighted scoring changes ranking
    print("\nTest 8: Weighted scoring ranks shared-interest candidate higher")
    sys5 = FriendRecommendationSystem()
    sys5.register_user("me", "Me", 25, ["hiking", "music"])
    sys5.register_user("f1", "F1", 25, [])
    sys5.register_user("f2", "F2", 25, [])
    sys5.register_user("cand_a", "CandA", 25, ["cooking"])
    sys5.register_user("cand_b", "CandB", 25, ["hiking", "music"])
    sys5.add_friendship("me", "f1")
    sys5.add_friendship("me", "f2")
    sys5.add_friendship("f1", "cand_a")
    sys5.add_friendship("f2", "cand_a")
    sys5.add_friendship("f1", "cand_b")
    sys5.add_friendship("f2", "cand_b")
    recs_w = sys5.get_recommendations("me", use_weighted=True)
    if recs_w and recs_w[0]["user_id"] == "cand_b":
        print("  PASSED - shared interests break the tie")
        passed += 1
    else:
        print(f"  FAILED - got {recs_w}")
        failed += 1

    # Test 9 (Phase 3): 50,000 user scale test
    print("\nTest 9: System handles 50,000 users")
    sys6 = FriendRecommendationSystem()
    interests_pool = ["music", "art", "sports", "gaming", "cooking",
                      "travel", "reading", "hiking", "photography", "coding"]
    try:
        for i in range(50000):
            sys6.register_user(
                f"user_{i}", f"User {i}",
                random.randint(18, 65),
                random.sample(interests_pool, random.randint(1, 3))
            )
        for i in range(50000):
            for _ in range(random.randint(2, 5)):
                j = random.randint(0, 49999)
                if i != j:
                    try:
                        sys6.add_friendship(f"user_{i}", f"user_{j}")
                    except (KeyError, ValueError):
                        pass
        start = time.time()
        recs = sys6.get_recommendations("user_0", top_k=5)
        elapsed = (time.time() - start) * 1000
        print(f"  PASSED - 50K users, pipeline in {elapsed:.1f}ms, got {len(recs)} recs")
        passed += 1
    except Exception as e:
        print(f"  FAILED - {e}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed


# ================================================================
#  PHASE 2 vs PHASE 3 BENCHMARKS
# ================================================================

def run_benchmarks():
    print("\n" + "=" * 60)
    print("  PHASE 2 vs PHASE 3 PERFORMANCE COMPARISON")
    print("=" * 60)

    interests_pool = ["music", "art", "sports", "gaming", "cooking",
                      "travel", "reading", "hiking", "photography", "coding"]
    test_sizes = [500, 1000, 5000, 10000, 50000]
    results = []

    for n in test_sizes:
        print(f"\n  Building network: {n} users...", end=" ", flush=True)

        sys3 = FriendRecommendationSystem()
        p2_graph = Phase2Graph()
        p2_ht = Phase2HashTable(capacity=16)

        for i in range(n):
            ints = random.sample(interests_pool, random.randint(1, 3))
            sys3.register_user(f"user_{i}", f"User {i}", random.randint(18, 65), ints)
            p2_graph.add_user(f"user_{i}")
            p2_ht.insert(f"user_{i}", f"User {i}")

        num_edges = 0
        for i in range(n):
            for _ in range(random.randint(2, 5)):
                j = random.randint(0, n - 1)
                if i != j:
                    try:
                        sys3.add_friendship(f"user_{i}", f"user_{j}")
                    except (KeyError, ValueError):
                        pass
                    p2_graph.add_friendship(f"user_{i}", f"user_{j}")
                    num_edges += 1
        print(f"{num_edges} edges")

        test_users = [f"user_{random.randint(0, n-1)}" for _ in range(20)]

        # BFS benchmark
        start = time.time()
        for uid in test_users:
            p2_graph.bfs_friend_suggestions(uid)
        p2_bfs = (time.time() - start) / len(test_users) * 1000

        start = time.time()
        for uid in test_users:
            sys3.network.bfs_friend_suggestions(uid)
        p3_bfs = (time.time() - start) / len(test_users) * 1000

        # Hash lookup benchmark
        start = time.time()
        for _ in range(200):
            p2_ht.lookup(f"user_{random.randint(0, n-1)}")
        p2_hash = (time.time() - start) / 200 * 1000

        sys3.profiles.reset_probe_counter()
        start = time.time()
        for _ in range(200):
            sys3.profiles.lookup(f"user_{random.randint(0, n-1)}")
        p3_hash = (time.time() - start) / 200 * 1000
        p3_probes = sys3.profiles.get_avg_probes()

        # Heap benchmark
        sample_dict = {f"user_{i}": random.randint(1, 10) for i in range(min(n, 500))}

        start = time.time()
        for _ in range(50):
            h = Phase2Heap()
            for uid, count in sample_dict.items():
                h.insert(count, uid)
            for _ in range(min(5, len(sample_dict))):
                h.extract_max()
        p2_heap = (time.time() - start) / 50 * 1000

        start = time.time()
        for _ in range(50):
            h = MaxHeap()
            items = [(count, uid) for uid, count in sample_dict.items()]
            h.build_heap(items)
            h.get_top_k(5)
        p3_heap = (time.time() - start) / 50 * 1000

        # Full pipeline
        start = time.time()
        for uid in test_users:
            sys3.get_recommendations(uid, top_k=5)
        p3_pipeline = (time.time() - start) / len(test_users) * 1000

        row = {
            "n": n,
            "p2_bfs": p2_bfs, "p3_bfs": p3_bfs,
            "p2_hash": p2_hash, "p3_hash": p3_hash,
            "p2_heap": p2_heap, "p3_heap": p3_heap,
            "p3_pipeline": p3_pipeline,
            "p3_probes": p3_probes,
        }
        results.append(row)

        bfs_pct = ((p2_bfs - p3_bfs) / p2_bfs * 100) if p2_bfs > 0 else 0
        heap_pct = ((p2_heap - p3_heap) / p2_heap * 100) if p2_heap > 0 else 0

        print(f"    BFS:  Phase2={p2_bfs:.3f}ms  Phase3={p3_bfs:.3f}ms  ({bfs_pct:+.1f}%)")
        print(f"    Hash: Phase2={p2_hash:.4f}ms  Phase3={p3_hash:.4f}ms  probes={p3_probes:.2f}")
        print(f"    Heap: Phase2={p2_heap:.3f}ms  Phase3={p3_heap:.3f}ms  ({heap_pct:+.1f}%)")
        print(f"    Full pipeline: {p3_pipeline:.3f}ms")

    return results


def generate_charts(results, output_dir="../Results"):
    """Generate comparison charts and CSV in the Results folder."""
    os.makedirs(output_dir, exist_ok=True)

    # --- Save CSV of benchmark results ---
    csv_path = os.path.join(output_dir, "benchmark_results.csv")
    with open(csv_path, "w") as f:
        f.write("network_size,p2_bfs_ms,p3_bfs_ms,bfs_improvement_pct,"
                "p2_hash_ms,p3_hash_ms,p3_avg_probes,"
                "p2_heap_ms,p3_heap_ms,heap_improvement_pct,"
                "p3_pipeline_ms\n")
        for r in results:
            bfs_pct = ((r["p2_bfs"] - r["p3_bfs"]) / r["p2_bfs"] * 100) if r["p2_bfs"] > 0 else 0
            heap_pct = ((r["p2_heap"] - r["p3_heap"]) / r["p2_heap"] * 100) if r["p2_heap"] > 0 else 0
            f.write(f"{r['n']},{r['p2_bfs']:.4f},{r['p3_bfs']:.4f},{bfs_pct:.1f},"
                    f"{r['p2_hash']:.4f},{r['p3_hash']:.4f},{r['p3_probes']:.2f},"
                    f"{r['p2_heap']:.4f},{r['p3_heap']:.4f},{heap_pct:.1f},"
                    f"{r['p3_pipeline']:.4f}\n")
    print(f"  CSV saved: {csv_path}")

    # --- Generate charts ---
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  matplotlib not available, skipping charts")
        return

    sizes = [r["n"] for r in results]
    labels = [f"{n//1000}K" if n >= 1000 else str(n) for n in sizes]
    x = range(len(sizes))
    w = 0.35

    # Chart 1: BFS
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - w/2 for i in x], [r["p2_bfs"] for r in results], w,
           label="Phase 2 (list queue)", color="#d9534f")
    ax.bar([i + w/2 for i in x], [r["p3_bfs"] for r in results], w,
           label="Phase 3 (deque)", color="#5cb85c")
    ax.set_xlabel("Network Size")
    ax.set_ylabel("Avg BFS Time (ms)")
    ax.set_title("BFS Traversal: Phase 2 vs Phase 3")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "bfs_comparison.png"), dpi=150)
    plt.close()

    # Chart 2: Heap
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - w/2 for i in x], [r["p2_heap"] for r in results], w,
           label="Phase 2 (repeated insert)", color="#d9534f")
    ax.bar([i + w/2 for i in x], [r["p3_heap"] for r in results], w,
           label="Phase 3 (Floyd's build)", color="#5cb85c")
    ax.set_xlabel("Candidate Pool Size")
    ax.set_ylabel("Heap Build + Extract Top-5 (ms)")
    ax.set_title("Heap Performance: Phase 2 vs Phase 3")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "heap_comparison.png"), dpi=150)
    plt.close()

    # Chart 3: Pipeline scaling
    fig, ax = plt.subplots(figsize=(8, 5))
    pipeline = [r["p3_pipeline"] for r in results]
    ax.plot(sizes, pipeline, "o-", color="#337ab7", linewidth=2, markersize=8)
    for s, v in zip(sizes, pipeline):
        ax.annotate(f"{v:.2f}ms", (s, v), textcoords="offset points",
                    xytext=(0, 10), ha='center', fontsize=8)
    ax.set_xlabel("Network Size (users)")
    ax.set_ylabel("Full Pipeline Time (ms)")
    ax.set_title("Pipeline Scaling: 500 to 50,000 Users")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "scaling_chart.png"), dpi=150)
    plt.close()

    print(f"  Charts saved to {output_dir}/")


# ================================================================
#  MAIN
# ================================================================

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
    results = run_benchmarks()

    print("\n\nGenerating comparison charts and CSV...")
    # Determine Results directory relative to this script's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, "..", "Results")
    generate_charts(results, results_dir)