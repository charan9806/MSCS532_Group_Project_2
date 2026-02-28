"""
Test Suite: test_friendship_graph.py
Tests for the FriendshipGraph class.
Run: python test_friendship_graph.py
"""

from friendship_graph import FriendshipGraph


def run_graph_tests():
    """
    Comprehensive test suite for the FriendshipGraph class.
    Tests normal operations, edge cases, and error handling.
    """
    print("=" * 60)
    print("  GRAPH MODULE - TEST SUITE")
    print("=" * 60)
    passed = 0
    failed = 0

    # Test 1: Basic user registration
    print("\nTest 1: Adding users to the graph")
    g = FriendshipGraph()
    g.add_user("alice")
    g.add_user("bob")
    if g.get_user_count() == 2 and g.has_user("alice") and g.has_user("bob"):
        print("  PASSED - 2 users registered correctly")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 2: Duplicate user handling
    print("\nTest 2: Adding duplicate user (should not crash or double-count)")
    g.add_user("alice")
    if g.get_user_count() == 2:
        print("  PASSED - duplicate ignored, still 2 users")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 3: Invalid user_id
    print("\nTest 3: Adding invalid user_id (empty string)")
    try:
        g.add_user("")
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - ValueError raised as expected")
        passed += 1

    # Test 4: Adding friendships
    print("\nTest 4: Creating friendships")
    g.add_friendship("alice", "bob")
    if "bob" in g.get_friends("alice") and "alice" in g.get_friends("bob"):
        print("  PASSED - bidirectional friendship created")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 5: Self-friendship prevention
    print("\nTest 5: Preventing self-friendship")
    try:
        g.add_friendship("alice", "alice")
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - self-friendship blocked")
        passed += 1

    # Test 6: Friendship removal
    print("\nTest 6: Removing a friendship")
    g2 = FriendshipGraph()
    g2.add_friendship("alice", "bob")
    g2.remove_friendship("alice", "bob")
    if "bob" not in g2.get_friends("alice") and "alice" not in g2.get_friends("bob"):
        print("  PASSED - friendship removed from both sides")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 7: Removing nonexistent friendship
    print("\nTest 7: Removing friendship that doesn't exist")
    try:
        g2.remove_friendship("alice", "bob")
        print("  FAILED - should have raised ValueError")
        failed += 1
    except ValueError:
        print("  PASSED - ValueError raised for missing friendship")
        passed += 1

    # Test 8: User removal
    print("\nTest 8: Removing a user from the network")
    g3 = FriendshipGraph()
    g3.add_friendship("alice", "bob")
    g3.add_friendship("alice", "charlie")
    g3.remove_user("alice")
    if not g3.has_user("alice") and "alice" not in g3.get_friends("bob"):
        print("  PASSED - user and all their edges removed")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 9: BFS suggestions on a real network
    print("\nTest 9: BFS friend suggestions")
    g4 = FriendshipGraph()
    g4.add_friendship("alice", "bob")
    g4.add_friendship("alice", "charlie")
    g4.add_friendship("bob", "david")
    g4.add_friendship("charlie", "david")
    suggestions = g4.bfs_friend_suggestions("alice")
    if "david" in suggestions and suggestions["david"] == 2:
        print(f"  PASSED - david suggested with {suggestions['david']} mutual friends")
        passed += 1
    else:
        print(f"  FAILED - got {suggestions}")
        failed += 1

    # Test 10: BFS on isolated user (no friends)
    print("\nTest 10: BFS for a user with no friends")
    g4.add_user("loner")
    suggestions = g4.bfs_friend_suggestions("loner")
    if suggestions == {}:
        print("  PASSED - empty suggestions for isolated user")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 11: BFS on nonexistent user
    print("\nTest 11: BFS for a user that doesn't exist")
    suggestions = g4.bfs_friend_suggestions("ghost")
    if suggestions == {}:
        print("  PASSED - empty suggestions for unknown user")
        passed += 1
    else:
        print("  FAILED")
        failed += 1

    # Test 12: Mutual friends computation
    print("\nTest 12: Counting mutual friends")
    mutual = g4.get_mutual_friends("bob", "charlie")
    if mutual == {"alice", "david"}:
        print(f"  PASSED - mutual friends: {mutual}")
        passed += 1
    else:
        print(f"  FAILED - got {mutual}")
        failed += 1

    # Test 13: Edge count
    print("\nTest 13: Edge count accuracy")
    g5 = FriendshipGraph()
    g5.add_friendship("a", "b")
    g5.add_friendship("b", "c")
    g5.add_friendship("c", "a")
    if g5.get_edge_count() == 3:
        print("  PASSED - 3 edges counted correctly")
        passed += 1
    else:
        print(f"  FAILED - got {g5.get_edge_count()}")
        failed += 1

    print(f"\n{'=' * 60}")
    print(f"  RESULTS: {passed} passed, {failed} failed out of {passed + failed}")
    print(f"{'=' * 60}")
    return passed, failed




if __name__ == "__main__":
    run_graph_tests()