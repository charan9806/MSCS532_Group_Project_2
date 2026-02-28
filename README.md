# Friend Recommendation System — Phase 2: Proof of Concept

**Course:** MSCS532 – Algorithms and Data Structures  
**University:** University of the Cumberlands  
**Instructor:** Dr. Michael Solomon  
**Group 2:** Anushka Nanaware, Shanmukh charan Reddy Sabbasani, Rajiv Agrawal, Aashish Sapkota

---

## What This Project Does

This system takes a social network—users and their friendships—and figures out who you should connect with next. It works the same way your brain does at a party: if two of your friends both know someone you have never met, that person is probably worth talking to.

Under the hood, three data structures handle the heavy lifting:

- A **hash table** stores user profiles so we can look anyone up almost instantly.
- An **adjacency-list graph** maps out who is friends with whom, and a breadth-first search finds friends-of-friends.
- A **max-heap** ranks those candidates so the person with the most mutual connections shows up first.

The whole pipeline runs in under a millisecond for networks of a few thousand users.


## Project Structure

├── friendship_graph.py              # Graph implementation (Anushka)
├── profile_store.py                 # Hash table implementation (Shanmukh)
├── suggestion_ranker.py             # Max-heap implementation (Rajiv)
├── recommendation_system.py         # Integration pipeline (Aashish)
├── friendship_graph_test.py         # Graph tests (13 tests)
├── profile_store_test.py            # Hash table tests (12 tests)
├── suggestion_rank_test.py        # Heap tests (13 tests)
├── recommendation_system_test.py    # Integration tests + demo + benchmarks (7 tests)
└── README.md                        # This file


## How to Run

You need Python 3.7 or higher. No external packages are required—everything uses the standard library.

### Run everything (all 45 tests + demo + benchmarks):

```bash
python recommendation_system.py_test
```

This will:
1. Run all 45 tests across all four modules
2. Print a pass/fail summary
3. Run a demonstration with sample users and friendships
4. Benchmark hash lookups, BFS traversal, and the full pipeline at 100, 500, 1000, and 5000 users

### Run individual module tests:

```bash
python friendship_graph.py_test      # 13 graph tests
python profile_store.py_test         # 12 hash table tests
python suggestion_ranker.py_test     # 13 heap tests
```

### Use the implementation in your own code:

```python
from recommendation_system import FriendRecommendationSystem

system = FriendRecommendationSystem()
system.register_user("alice", "Alice Johnson", 28, ["hiking", "photography"])
system.register_user("bob", "Bob Smith", 32, ["gaming", "photography"])
system.add_friendship("alice", "bob")

recommendations = system.get_recommendations("alice", top_k=5)
```

### Expected output (test summary):

```
#  ALL TESTS: 45 passed, 0 failed
```

## How the Pipeline Works

Given a target user, the system runs four steps:

1. **BFS on the graph** — Starting from the target user, BFS explores outward in layers. Direct friends (depth 1) are skipped since you already know them. Friends-of-friends (depth 2) become the candidate pool.

2. **Mutual friend counting** — For each candidate, the system computes how many of the target user's direct friends are also friends with that candidate. This is done through set intersection on the adjacency lists.

3. **Heap ranking** — Candidates and their mutual friend counts go into the max-heap. The top-k are extracted in descending order of mutual connections.

4. **Profile lookup** — The hash table provides full profile details (name, age, interests) for each recommended user.