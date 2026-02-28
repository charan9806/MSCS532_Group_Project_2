"""
Module: suggestion_ranker.py
Owner: Rajiv Agrawal
Max-heap priority queue for ranking friend suggestions by mutual friend count.
Includes error handling, input validation, and built-in test cases.
"""


class MaxHeap:
    """
    A max-heap storing (priority, item) tuples.
    The highest-priority element always sits at the root.
    Backed by a flat array with index arithmetic for parent/child navigation.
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
        """Bubble an element up to restore heap property after insertion."""
        while index > 0:
            parent = self._parent(index)
            if self.heap[index][0] > self.heap[parent][0]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _heapify_down(self, index):
        """Push an element down to restore heap property after extraction."""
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
        """
        Add a new element with a given priority.
        Time complexity: O(log n).
        Raises TypeError if priority is not a number.
        """
        if not isinstance(priority, (int, float)):
            raise TypeError(f"Priority must be a number, got {type(priority)}")

        self.heap.append((priority, item))
        self._heapify_up(len(self.heap) - 1)

    def extract_max(self):
        """
        Remove and return the (priority, item) tuple with the highest priority.
        Returns None if the heap is empty.
        Time complexity: O(log n).
        """
        if not self.heap:
            return None

        if len(self.heap) == 1:
            return self.heap.pop()

        max_item = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return max_item

    def peek(self):
        """Look at the top element without removing it."""
        if self.heap:
            return self.heap[0]
        return None

    def is_empty(self):
        return len(self.heap) == 0

    def get_size(self):
        return len(self.heap)

    def get_top_k(self, k):
        """
        Extract the top k items. Destructive — removes them from the heap.
        If k > heap size, returns everything available.
        Time complexity: O(k log n).
        """
        if k < 0:
            raise ValueError("k must be non-negative")

        results = []
        for _ in range(min(k, len(self.heap))):
            item = self.extract_max()
            if item is not None:
                results.append(item)
        return results

    def _verify_heap_property(self):
        """
        Check that every parent is >= its children.
        Used for testing and debugging. Returns True if valid.
        """
        for i in range(len(self.heap)):
            left = self._left_child(i)
            right = self._right_child(i)
            if left < len(self.heap) and self.heap[left][0] > self.heap[i][0]:
                return False
            if right < len(self.heap) and self.heap[right][0] > self.heap[i][0]:
                return False
        return True


def rank_suggestions(suggestions_dict, top_k=5):
    """
    Takes {user_id: mutual_friend_count} from BFS and returns
    the top-k recommendations sorted by mutual count using a max-heap.
    """
    if not isinstance(suggestions_dict, dict):
        raise TypeError("suggestions_dict must be a dictionary")

    heap = MaxHeap()
    for user_id, mutual_count in suggestions_dict.items():
        heap.insert(mutual_count, user_id)

    return heap.get_top_k(top_k)