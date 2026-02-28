"""
Module: friendship_graph.py
Owner: Anushka Nanaware
Handles the social network graph using an adjacency list with BFS traversal.
Includes error handling, input validation, and built-in test cases.
"""


class FriendshipGraph:
    """
    Represents a social network as an undirected graph.
    Each node is a user_id string, and each edge is a mutual friendship.
    Internally uses a dictionary of sets as the adjacency list.
    """

    def __init__(self):
        self.adjacency_list = {}

    def add_user(self, user_id):
        """
        Add a new user node to the graph.
        Raises ValueError if user_id is empty or not a string.
        Silently skips if the user already exists.
        """
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError(f"user_id must be a non-empty string, got: {repr(user_id)}")

        if user_id not in self.adjacency_list:
            self.adjacency_list[user_id] = set()

    def remove_user(self, user_id):
        """
        Remove a user and all their friendship edges from the graph.
        Raises KeyError if the user does not exist.
        """
        if user_id not in self.adjacency_list:
            raise KeyError(f"User '{user_id}' does not exist in the network.")

        # Remove this user from all neighbor lists first
        for friend in self.adjacency_list[user_id]:
            self.adjacency_list[friend].discard(user_id)

        del self.adjacency_list[user_id]

    def add_friendship(self, user1, user2):
        """
        Create a mutual friendship between two users.
        Both users are auto-registered if they don't exist yet.
        Raises ValueError if a user tries to friend themselves.
        """
        if user1 == user2:
            raise ValueError("A user cannot be friends with themselves.")

        self.add_user(user1)
        self.add_user(user2)
        self.adjacency_list[user1].add(user2)
        self.adjacency_list[user2].add(user1)

    def remove_friendship(self, user1, user2):
        """
        Remove the friendship edge between two users.
        Raises KeyError if either user doesn't exist.
        Raises ValueError if the friendship doesn't exist.
        """
        if user1 not in self.adjacency_list:
            raise KeyError(f"User '{user1}' does not exist.")
        if user2 not in self.adjacency_list:
            raise KeyError(f"User '{user2}' does not exist.")
        if user2 not in self.adjacency_list[user1]:
            raise ValueError(f"No friendship exists between '{user1}' and '{user2}'.")

        self.adjacency_list[user1].discard(user2)
        self.adjacency_list[user2].discard(user1)

    def get_friends(self, user_id):
        """Return the set of direct friends. Returns empty set for unknown users."""
        return self.adjacency_list.get(user_id, set())

    def get_user_count(self):
        """Return the total number of users in the network."""
        return len(self.adjacency_list)

    def get_edge_count(self):
        """Return the total number of friendships (each counted once)."""
        total = sum(len(friends) for friends in self.adjacency_list.values())
        return total // 2  # each edge counted twice in undirected graph

    def has_user(self, user_id):
        """Check if a user exists in the graph."""
        return user_id in self.adjacency_list

    def get_mutual_friend_count(self, user1, user2):
        """Count the number of friends shared between two users."""
        friends1 = self.get_friends(user1)
        friends2 = self.get_friends(user2)
        return len(friends1.intersection(friends2))

    def get_mutual_friends(self, user1, user2):
        """Return the actual set of mutual friends between two users."""
        friends1 = self.get_friends(user1)
        friends2 = self.get_friends(user2)
        return friends1.intersection(friends2)

    def bfs_friend_suggestions(self, user_id, max_depth=2):
        """
        Use BFS to find friend-of-friend suggestions within max_depth hops.
        Returns a dict of {suggested_user: mutual_friend_count}.
        Returns empty dict if user doesn't exist or has no friends.
        """
        if user_id not in self.adjacency_list:
            return {}

        direct_friends = self.get_friends(user_id)

        # Edge case: user has no friends, so no suggestions possible
        if not direct_friends:
            return {}

        visited = {user_id}
        queue = [(user_id, 0)]
        suggestions = {}

        while queue:
            current_user, depth = queue.pop(0)

            if depth >= max_depth:
                continue

            for neighbor in self.get_friends(current_user):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, depth + 1))

                    if neighbor not in direct_friends and neighbor != user_id:
                        mutual_count = self.get_mutual_friend_count(user_id, neighbor)
                        suggestions[neighbor] = mutual_count

        return suggestions

    def display_graph(self):
        """Print the friendship network in a readable format."""
        print(f"\n--- Friendship Network ({self.get_user_count()} users, "
              f"{self.get_edge_count()} friendships) ---")
        for user in sorted(self.adjacency_list.keys()):
            friends = sorted(self.adjacency_list[user])
            print(f"  {user} -> [{', '.join(friends)}]")
        print()