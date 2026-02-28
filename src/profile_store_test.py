"""
Test Suite: test_profile_store.py
Tests for the HashTable and UserProfile classes.
Run: python test_profile_store.py
"""

from profile_store import UserProfile, HashTable


def run_hashtable_tests():
    """
    Comprehensive test suite for the HashTable and UserProfile classes.
    Covers normal operations, edge cases, and error paths.
    """
    print("=" * 60)
    print("  HASH TABLE MODULE - TEST SUITE")
    print("=" * 60)
    passed = 0
    failed = 0

    # Test 1: Basic insertion and lookup
    print("\nTest 1: Insert and lookup a profile")
    ht = HashTable(initial_capacity=8)
    alice = UserProfile("alice", "Alice Johnson", 28, ["photography", "hiking"])
    ht.insert(alice)
    result = ht.lookup("alice")
    if result is not None and result.name == "Alice Johnson":
        print("  PASSED - Alice found in table")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 2: Lookup of nonexistent key
    print("\nTest 2: Lookup nonexistent user")
    result = ht.lookup("nobody")
    if result is None:
        print("  PASSED - returns None for missing user")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 3: Deletion
    print("\nTest 3: Delete a user")
    ht.insert(UserProfile("bob", "Bob Smith", 32, ["gaming"]))
    deleted = ht.delete("bob")
    if deleted and not ht.contains("bob"):
        print("  PASSED - Bob deleted successfully")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 4: Delete nonexistent user
    print("\nTest 4: Delete user that doesn't exist")
    result = ht.delete("ghost")
    if result is False:
        print("  PASSED - returns False for missing user")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 5: Probe chain survives deletion
    print("\nTest 5: Lookup works after deletion in probe chain")
    ht2 = HashTable(initial_capacity=4)
    # Force collisions by using small capacity
    profiles = [
        UserProfile("a", "User A", 25, []),
        UserProfile("b", "User B", 26, []),
        UserProfile("c", "User C", 27, []),
    ]
    for p in profiles:
        ht2.insert(p)
    ht2.delete("a")
    # b and c should still be findable despite a being deleted
    if ht2.contains("b") and ht2.contains("c"):
        print("  PASSED - probe chain intact after deletion")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 6: Automatic resizing
    print("\nTest 6: Table auto-resizes when load factor exceeded")
    ht3 = HashTable(initial_capacity=4, load_factor_threshold=0.7)
    for i in range(10):
        ht3.insert(UserProfile(f"user{i}", f"User {i}", 20 + i, []))
    stats = ht3.get_stats()
    if stats["capacity"] > 4 and stats["resize_count"] > 0:
        print(f"  PASSED - resized {stats['resize_count']} times, "
              f"capacity now {stats['capacity']}")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 7: All users still accessible after resize
    print("\nTest 7: All entries survive resize")
    all_found = all(ht3.contains(f"user{i}") for i in range(10))
    if all_found and ht3.size == 10:
        print("  PASSED - all 10 users accessible after resize")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 8: Update existing profile
    print("\nTest 8: Updating an existing profile")
    ht.insert(UserProfile("alice", "Alice Smith", 29, ["travel"]))
    result = ht.lookup("alice")
    if result.name == "Alice Smith" and result.age == 29:
        print("  PASSED - profile updated in place")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 9: Invalid profile creation
    print("\nTest 9: Creating profile with invalid age")
    try:
        UserProfile("bad", "Bad User", -5, [])
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - ValueError raised for negative age")
        passed += 1

    # Test 10: Invalid user_id type for lookup
    print("\nTest 10: Lookup with non-string key")
    try:
        ht.lookup(123)
        print("  FAILED - should have raised TypeError")
        failed += 1
    except TypeError:
        print("  PASSED - TypeError raised for integer key")
        passed += 1

    # Test 11: Empty string profile
    print("\nTest 11: Creating profile with empty name")
    try:
        UserProfile("test", "", 25, [])
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - ValueError raised for empty name")
        passed += 1

    # Test 12: get_all_users
    print("\nTest 12: Retrieving all active users")
    ht4 = HashTable(initial_capacity=8)
    ht4.insert(UserProfile("x", "User X", 20, []))
    ht4.insert(UserProfile("y", "User Y", 21, []))
    ht4.insert(UserProfile("z", "User Z", 22, []))
    ht4.delete("y")
    all_users = ht4.get_all_users()
    ids = {u.user_id for u in all_users}
    if ids == {"x", "z"}:
        print("  PASSED - deleted user excluded from results")
        passed += 1
    else:
        print(f"  FAILED - got {ids}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed




if __name__ == "__main__":
    run_hashtable_tests()