"""
Test Suite: test_profile_store.py
Tests for the optimized HashTable with double hashing and prime sizing.
Phase 2 tests (1-12) plus Phase 3 probe analysis tests (13-14).
Run: python test_profile_store.py
"""

from profile_store import UserProfile, HashTable


def run_hashtable_tests():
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
    profiles = [
        UserProfile("a", "User A", 25, []),
        UserProfile("b", "User B", 26, []),
        UserProfile("c", "User C", 27, []),
    ]
    for p in profiles:
        ht2.insert(p)
    ht2.delete("a")
    if ht2.contains("b") and ht2.contains("c"):
        print("  PASSED - probe chain intact after deletion")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 6: Automatic resizing
    print("\nTest 6: Table auto-resizes when load factor exceeded")
    ht3 = HashTable(initial_capacity=4, load_factor_threshold=0.7)
    initial_cap = ht3.capacity
    for i in range(20):
        ht3.insert(UserProfile(f"user{i}", f"User {i}", 20 + i, []))
    stats = ht3.get_stats()
    if stats["capacity"] > initial_cap and stats["resize_count"] > 0:
        print(f"  PASSED - resized {stats['resize_count']} times, "
              f"capacity now {stats['capacity']} (prime)")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 7: All users still accessible after resize
    print("\nTest 7: All entries survive resize")
    all_found = all(ht3.contains(f"user{i}") for i in range(20))
    if all_found and ht3.size == 20:
        print("  PASSED - all 20 users accessible after resize")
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

    # Test 13 (Phase 3): Double hashing reduces average probes under heavy load
    print("\nTest 13: Average probe count stays low under heavy load")
    ht5 = HashTable(initial_capacity=16, load_factor_threshold=0.9)
    for i in range(14):
        ht5.insert(UserProfile(f"heavy{i}", f"Heavy {i}", 20, []))
    ht5.reset_probe_counter()
    for i in range(14):
        ht5.lookup(f"heavy{i}")
    avg = ht5.get_avg_probes()
    if avg < 3.0:
        print(f"  PASSED - avg probes = {avg:.2f} (under 3.0 at ~82% load)")
        passed += 1
    else:
        print(f"  FAILED - avg probes = {avg:.2f} (too high)")
        failed += 1

    # Test 14 (Phase 3): Table capacity is always prime
    print("\nTest 14: Table uses prime-sized capacity")
    ht6 = HashTable(initial_capacity=10)
    cap = ht6.capacity
    if cap == 17:
        print(f"  PASSED - capacity = {cap} (prime, next after 10)")
        passed += 1
    else:
        print(f"  FAILED - capacity = {cap} (expected 17)")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed


if __name__ == "__main__":
    run_hashtable_tests()