# Friend Recommendation System — Phase 3: Optimization and Scaling

**Course:** MSCS532 – Algorithms and Data Structures  
**University:** University of the Cumberlands  
**Instructor:** Dr. Michael Solomon  
**Group 2:** Anushka Nanaware, Shanmukh charan Reddy Sabbasani, Rajiv Agrawal, Aashish Sapkota

---

## What Changed Since Phase 2

Phase 2 gave us a working pipeline that passed 45 tests and handled a few thousand users. Phase 3 makes it faster, smarter, and bigger.

The three biggest improvements:

- **BFS got 50% faster** by swapping the Python list queue for a 'deque'. Calling 'list.pop(0)' shifts every remaining element one slot to the left, which is O(n). 'deque.popleft()' does it in O(1). Four lines of code, half the runtime at 50,000 users.

- **The hash table stopped clustering** by switching from linear probing to double hashing with prime-sized tables. Linear probing lets collisions pile up into long runs. Double hashing gives each key its own step size, so the clusters never form in the first place.

- **The heap builds in O(n) now** using Floyd's algorithm instead of inserting elements one at a time (which costs O(n log n)). Load everything into the array first, then fix from the bottom up.

We also added two new features:

- **Weighted scoring** — Phase 2 ranked candidates purely by mutual friend count. Now the system also factors in shared interests, so two candidates with equal mutual friends get separated by how much they have in common with you.

- **BFS caching** — Optional. When turned on, repeated BFS calls for the same user skip the traversal and return a cached copy. The cache clears automatically any time the graph changes.

The full pipeline runs in under 0.13 ms at 50,000 users.

---

## Project Structure

'''
MSCS532_GROUP_PROJECT_2/
├── Results/
│   ├── benchmark_results.csv           # Raw timing data across 5 network sizes
│   ├── bfs_comparison.png              # Phase 2 vs Phase 3 BFS bar chart
│   ├── heap_comparison.png             # Phase 2 vs Phase 3 heap bar chart
│   └── scaling_chart.png               # Pipeline scaling line chart (500→50K)
├── src/
│   ├── friendship_graph.py             # Graph with deque BFS and caching
│   ├── profile_store.py                # Hash table with double hashing
│   ├── suggestion_ranker.py            # Max-heap with Floyd's build + weighted scoring
│   ├── recommendation_system.py        # Integration pipeline
│   ├── friendship_graph_test.py        # Graph tests (15 tests)
│   ├── profile_store_test.py           # Hash table tests (14 tests)
│   ├── suggestion_rank_test.py         # Heap tests (17 tests)
│   └── recommendation_system_test.py   # Integration tests + demo + benchmarks (9 tests)
└── README.md
'''

---

## How to Run

You need Python 3.8 or higher. The only optional dependency is 'matplotlib' for generating the charts. Everything else uses the standard library.

'''bash
pip install matplotlib
'''

### Run everything (all 55 tests + demo + benchmarks + charts):

'''bash
cd src
python recommendation_system_test.py
'''

This will:
1. Run all 55 tests across all four modules
2. Print a pass/fail summary
3. Run a demonstration with 12 sample users showing both mutual-only and weighted recommendations
4. Benchmark Phase 2 vs Phase 3 at 500, 1,000, 5,000, 10,000, and 50,000 users
5. Save charts and a CSV to the 'Results/' folder

### Run individual module tests:

'''bash
cd src
python friendship_graph_test.py      # 15 graph tests
python profile_store_test.py         # 14 hash table tests
python suggestion_rank_test.py       # 17 heap tests
'''

### Use the implementation in your own code:

'''python
from recommendation_system import FriendRecommendationSystem

system = FriendRecommendationSystem(enable_cache=True)
system.register_user("alice", "Alice Johnson", 28, ["hiking", "photography"])
system.register_user("bob", "Bob Smith", 32, ["gaming", "photography"])
system.add_friendship("alice", "bob")

# Mutual friends only (Phase 2 behavior)
recs = system.get_recommendations("alice", top_k=5)

# Weighted: mutual friends + shared interests (Phase 3)
recs = system.get_recommendations("alice", top_k=5, use_weighted=True)
'''

### Expected output (test summary):

'''
#  ALL TESTS: 55 passed, 0 failed
'''

---

## How the Pipeline Works

Same four-step pipeline as Phase 2, with optimizations at each stage:

1. **BFS on the graph** — Starting from the target user, BFS explores outward using a 'deque' instead of a list. Friends-of-friends become the candidate pool. Results can be cached.

2. **Mutual friend counting** — For each candidate, set intersection on the adjacency lists counts shared connections. Phase 3 accesses the adjacency list directly instead of going through a method call, shaving off dispatch overhead in the hot loop.

3. **Heap ranking** — Candidates go into the max-heap using Floyd's build-heap (O(n) instead of O(n log n)). When weighted mode is on, scores combine mutual friends and shared interests rather than using mutual count alone.

4. **Profile lookup** — The double-hashed table provides full profile details. Prime-sized tables keep probe counts low even under heavy load.

---

## Phase 2 vs Phase 3 at a Glance

BFS queue:
  Phase 2 — list.pop(0), which is O(n)
  Phase 3 — deque.popleft(), which is O(1)

Hash probing:
  Phase 2 — Linear probing
  Phase 3 — Double hashing with prime table sizes

Heap build:
  Phase 2 — One-at-a-time insert, O(n log n)
  Phase 3 — Floyd's build-heap, O(n)

Ranking signal:
  Phase 2 — Mutual friends only
  Phase 3 — Mutual friends + shared interests

Caching:
  Phase 2 — None
  Phase 3 — Optional BFS result cache

Test count:
  Phase 2 — 45
  Phase 3 — 55

Max scale tested:
  Phase 2 — 5,000 users
  Phase 3 — 50,000 users

Pipeline at 50K:
  Phase 3 — 0.13 ms