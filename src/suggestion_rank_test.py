"""
Test Suite: test_suggestion_ranker.py
Tests for MaxHeap with Floyd's build-heap and weighted scoring.
Phase 2 tests (1-13) plus Phase 3 tests (14-17).
Run: python test_suggestion_ranker.py
"""

from suggestion_ranker import MaxHeap, rank_suggestions, compute_weighted_score


def run_heap_tests():
    print("=" * 60)
    print("  MAX-HEAP MODULE - TEST SUITE")
    print("=" * 60)
    passed = 0
    failed = 0

    # Test 1: Basic insert and extract
    print("\nTest 1: Insert elements and extract max")
    h = MaxHeap()
    h.insert(3, "three")
    h.insert(7, "seven")
    h.insert(1, "one")
    result = h.extract_max()
    if result == (7, "seven"):
        print("  PASSED - max element (7) extracted first")
        passed += 1
    else:
        print(f"  FAILED - got {result}")
        failed += 1

    # Test 2: Heap property after multiple inserts
    print("\nTest 2: Heap property maintained after inserts")
    h2 = MaxHeap()
    for val in [4, 8, 2, 9, 1, 6, 3, 7, 5]:
        h2.insert(val, f"item_{val}")
    if h2._verify_heap_property():
        print("  PASSED - heap property holds")
        passed += 1
    else:
        print("  FAILED - heap property violated")
        failed += 1

    # Test 3: Extract all in sorted order
    print("\nTest 3: Extracting all elements gives descending order")
    extracted = []
    while not h2.is_empty():
        extracted.append(h2.extract_max()[0])
    if extracted == [9, 8, 7, 6, 5, 4, 3, 2, 1]:
        print("  PASSED - extracted in correct descending order")
        passed += 1
    else:
        print(f"  FAILED - got {extracted}")
        failed += 1

    # Test 4: Extract from empty heap
    print("\nTest 4: Extract from empty heap")
    h3 = MaxHeap()
    result = h3.extract_max()
    if result is None:
        print("  PASSED - returns None for empty heap")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 5: Peek without removing
    print("\nTest 5: Peek at top element")
    h4 = MaxHeap()
    h4.insert(10, "ten")
    h4.insert(5, "five")
    peeked = h4.peek()
    if peeked == (10, "ten") and h4.get_size() == 2:
        print("  PASSED - peek returns max without removing")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 6: Peek on empty heap
    print("\nTest 6: Peek on empty heap")
    h5 = MaxHeap()
    if h5.peek() is None:
        print("  PASSED - returns None for empty heap")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 7: get_top_k
    print("\nTest 7: Get top 3 from 6 elements")
    h6 = MaxHeap()
    for val, name in [(5, "E"), (2, "B"), (8, "H"), (1, "A"), (9, "I"), (3, "C")]:
        h6.insert(val, name)
    top3 = h6.get_top_k(3)
    priorities = [p for p, _ in top3]
    if priorities == [9, 8, 5]:
        print(f"  PASSED - top 3 priorities: {priorities}")
        passed += 1
    else:
        print(f"  FAILED - got {priorities}")
        failed += 1

    # Test 8: get_top_k with k larger than heap size
    print("\nTest 8: Get top 10 from heap with 3 remaining elements")
    result = h6.get_top_k(10)
    if len(result) == 3:
        print(f"  PASSED - returned all {len(result)} remaining elements")
        passed += 1
    else:
        print(f"  FAILED - got {len(result)} elements")
        failed += 1

    # Test 9: Invalid priority type
    print("\nTest 9: Insert with non-numeric priority")
    h7 = MaxHeap()
    try:
        h7.insert("high", "item")
        print("  FAILED - should have raised TypeError")
        failed += 1
    except TypeError:
        print("  PASSED - TypeError raised for string priority")
        passed += 1

    # Test 10: Negative k for get_top_k
    print("\nTest 10: get_top_k with negative k")
    h8 = MaxHeap()
    h8.insert(1, "a")
    try:
        h8.get_top_k(-1)
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - ValueError raised for negative k")
        passed += 1

    # Test 11: rank_suggestions integration
    print("\nTest 11: rank_suggestions function (now uses Floyd's build)")
    suggestions = {"eve": 3, "frank": 1, "grace": 4, "henry": 2, "ivy": 5}
    ranked = rank_suggestions(suggestions, top_k=3)
    names = [name for _, name in ranked]
    if names == ["ivy", "grace", "eve"]:
        print(f"  PASSED - top 3: {names}")
        passed += 1
    else:
        print(f"  FAILED - got {names}")
        failed += 1

    # Test 12: rank_suggestions with empty dict
    print("\nTest 12: rank_suggestions with no candidates")
    ranked = rank_suggestions({}, top_k=5)
    if ranked == []:
        print("  PASSED - empty list for no candidates")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 13: Single element heap
    print("\nTest 13: Single element insert and extract")
    h9 = MaxHeap()
    h9.insert(42, "answer")
    result = h9.extract_max()
    if result == (42, "answer") and h9.is_empty():
        print("  PASSED - single element handled correctly")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 14 (Phase 3): Floyd's build_heap produces valid heap
    print("\nTest 14: Floyd's build_heap creates valid max-heap")
    h10 = MaxHeap()
    items = [(3, "c"), (9, "i"), (1, "a"), (7, "g"), (5, "e"), (2, "b"), (8, "h")]
    h10.build_heap(items)
    if h10._verify_heap_property() and h10.peek()[0] == 9:
        print("  PASSED - valid heap with 9 at root")
        passed += 1
    else:
        print(f"  FAILED - property: {h10._verify_heap_property()}, peek: {h10.peek()}")
        failed += 1

    # Test 15 (Phase 3): Floyd's build gives same extraction order as repeated inserts
    print("\nTest 15: Floyd's build matches one-at-a-time insertion order")
    h11a = MaxHeap()
    h11a.build_heap([(4, "d"), (8, "h"), (2, "b"), (6, "f"), (1, "a")])
    h11b = MaxHeap()
    for p, v in [(4, "d"), (8, "h"), (2, "b"), (6, "f"), (1, "a")]:
        h11b.insert(p, v)
    order_a = [h11a.extract_max()[0] for _ in range(5)]
    order_b = [h11b.extract_max()[0] for _ in range(5)]
    if order_a == order_b == [8, 6, 4, 2, 1]:
        print("  PASSED - both methods produce identical descending order")
        passed += 1
    else:
        print(f"  FAILED - build: {order_a}, insert: {order_b}")
        failed += 1

    # Test 16 (Phase 3): Weighted score with shared interests
    print("\nTest 16: Weighted scoring boosts candidates with shared interests")
    score1 = compute_weighted_score(3, ["hiking", "music"], ["music", "art"])
    score2 = compute_weighted_score(3, ["hiking", "music"], ["cooking", "art"])
    if score1 > score2:
        print(f"  PASSED - 1 shared interest scores higher ({score1} > {score2})")
        passed += 1
    else:
        print(f"  FAILED - {score1} vs {score2}")
        failed += 1

    # Test 17 (Phase 3): Interest overlap breaks ties between equal mutual counts
    print("\nTest 17: Interest overlap breaks mutual friend ties")
    score_a = compute_weighted_score(2, ["hiking", "music", "art"], ["hiking", "music", "art"])
    score_b = compute_weighted_score(2, ["hiking", "music", "art"], ["cooking", "gaming", "sports"])
    if score_a > score_b:
        print(f"  PASSED - 3 shared interests beats 0 ({score_a} vs {score_b})")
        passed += 1
    else:
        print(f"  FAILED - {score_a} vs {score_b}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed


if __name__ == "__main__":
    run_heap_tests()