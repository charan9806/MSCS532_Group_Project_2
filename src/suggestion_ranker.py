"""
Module: suggestion_ranker.py
Phase 3 — Max-heap with Floyd's build-heap and weighted interest scoring.
Changes from Phase 2:
  - Added build_heap() using Floyd's bottom-up method: O(n) vs O(n log n)
  - Added weighted scoring that combines mutual friends with shared interests
  - rank_suggestions now uses build_heap instead of repeated inserts
"""


class MaxHeap:
    """
    A max-heap storing (priority, item) tuples.
    The highest-priority element always sits at the root.
    """

    def __init__(self):
        self.heap = []

    def _parent(self, index):
        return (index - 1) // 2

    def _left_child(self, index):
        return 2 * index + 1

    def _right_child(self, index):
        return 2 * index + 2

    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

    def _heapify_up(self, index):
        while index > 0:
            parent = self._parent(index)
            if self.heap[index][0] > self.heap[parent][0]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _heapify_down(self, index):
        size = len(self.heap)
        while True:
            largest = index
            left = self._left_child(index)
            right = self._right_child(index)
            if left < size and self.heap[left][0] > self.heap[largest][0]:
                largest = left
            if right < size and self.heap[right][0] > self.heap[largest][0]:
                largest = right
            if largest != index:
                self._swap(index, largest)
                index = largest
            else:
                break

    def insert(self, priority, item):
        if not isinstance(priority, (int, float)):
            raise TypeError(f"Priority must be a number, got {type(priority)}")
        self.heap.append((priority, item))
        self._heapify_up(len(self.heap) - 1)

    def build_heap(self, items):
        """
        Floyd's build-heap: load all items then fix from the bottom up.
        O(n) instead of O(n log n) from repeated single inserts.
        Items should be a list of (priority, item) tuples.
        """
        self.heap = list(items)
        last_internal = (len(self.heap) - 2) // 2
        for i in range(last_internal, -1, -1):
            self._heapify_down(i)

    def extract_max(self):
        if not self.heap:
            return None
        if len(self.heap) == 1:
            return self.heap.pop()
        max_item = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return max_item

    def peek(self):
        if self.heap:
            return self.heap[0]
        return None

    def is_empty(self):
        return len(self.heap) == 0

    def get_size(self):
        return len(self.heap)

    def get_top_k(self, k):
        if k < 0:
            raise ValueError("k must be non-negative")
        results = []
        for _ in range(min(k, len(self.heap))):
            item = self.extract_max()
            if item is not None:
                results.append(item)
        return results

    def _verify_heap_property(self):
        for i in range(len(self.heap)):
            left = self._left_child(i)
            right = self._right_child(i)
            if left < len(self.heap) and self.heap[left][0] > self.heap[i][0]:
                return False
            if right < len(self.heap) and self.heap[right][0] > self.heap[i][0]:
                return False
        return True


def compute_weighted_score(mutual_count, user_interests, candidate_interests,
                           mutual_weight=3.0, interest_weight=2.0):
    """
    Weighted scoring that combines mutual friend count with shared interests.
    Phase 2 ranked purely by mutual count. This adds interest overlap so that
    two candidates with equal mutual friends get separated by how much they
    have in common with the target user.
    """
    if not user_interests or not candidate_interests:
        shared = 0
    else:
        shared = len(set(user_interests) & set(candidate_interests))
    return (mutual_weight * mutual_count) + (interest_weight * shared)


def rank_suggestions(suggestions_dict, top_k=5):
    """
    Takes {user_id: mutual_friend_count} from BFS and returns
    the top-k ranked by mutual count. Now uses Floyd's build-heap.
    """
    if not isinstance(suggestions_dict, dict):
        raise TypeError("suggestions_dict must be a dictionary")

    items = [(count, uid) for uid, count in suggestions_dict.items()]
    heap = MaxHeap()
    heap.build_heap(items)
    return heap.get_top_k(top_k)


def rank_suggestions_weighted(suggestions_dict, user_interests, profile_lookup_fn,
                               top_k=5, mutual_weight=3.0, interest_weight=2.0):
    """
    Enhanced ranking that factors in shared interests alongside mutual friends.
    profile_lookup_fn(user_id) should return a UserProfile with .interests.
    """
    if not isinstance(suggestions_dict, dict):
        raise TypeError("suggestions_dict must be a dictionary")

    items = []
    for uid, mutual_count in suggestions_dict.items():
        profile = profile_lookup_fn(uid)
        candidate_interests = profile.interests if profile else []
        score = compute_weighted_score(
            mutual_count, user_interests, candidate_interests,
            mutual_weight, interest_weight
        )
        items.append((score, uid))

    heap = MaxHeap()
    heap.build_heap(items)
    return heap.get_top_k(top_k)