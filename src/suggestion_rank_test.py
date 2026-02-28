"""
Test Suite: test_suggestion_ranker.py
Tests for the MaxHeap class and rank_suggestions function.
Run: python test_suggestion_ranker.py
"""

from suggestion_ranker import MaxHeap, rank_suggestions


def run_heap_tests():
    """
    Comprehensive test suite for the MaxHeap and rank_suggestions.
    """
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
    if len(result) == 3:  # only 3 left after extracting 3 above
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
    print("\nTest 11: rank_suggestions function")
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

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed




if __name__ == "__main__":
    run_heap_tests()