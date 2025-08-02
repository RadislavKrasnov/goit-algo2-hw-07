import timeit
from functools import lru_cache
import matplotlib.pyplot as plt
import pandas as pd


class Node:
    def __init__(self, key, value, parent=None):
        self.key = key
        self.value = value
        self.parent = parent
        self.left = None
        self.right = None


class SplayTree:
    def __init__(self):
        self.root = None

    def _rotate_left(self, node):
        child = node.right

        if not child:
            return

        node.right = child.left

        if child.left:
            child.left.parent = node

        child.parent = node.parent

        if not node.parent:
            self.root = child
        elif node == node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child

        child.left = node
        node.parent = child

    def _rotate_right(self, node):
        child = node.left

        if not child:
            return

        node.left = child.right

        if child.right:
            child.right.parent = node

        child.parent = node.parent

        if not node.parent:
            self.root = child
        elif node == node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child

        child.right = node
        node.parent = child

    def _splay(self, node):
        while node.parent:
            parent_node = node.parent
            grandparent = parent_node.parent

            if not grandparent:
                # Zig
                if node == parent_node.left:
                    self._rotate_right(parent_node)
                else:
                    self._rotate_left(parent_node)
            elif node == parent_node.left and parent_node == grandparent.left:
                # Zig Zig left
                self._rotate_right(grandparent)
                self._rotate_right(parent_node)
            elif node == parent_node.right and parent_node == grandparent.right:
                # Zig Zig right
                self._rotate_left(grandparent)
                self._rotate_left(parent_node)
            elif node == parent_node.left and parent_node == grandparent.right:
                # Zig Zag left-right
                self._rotate_right(parent_node)
                self._rotate_left(grandparent)
            else:
                # Zig Zag right-left
                self._rotate_left(parent_node)
                self._rotate_right(grandparent)

    def insert(self, key, value):
        if not self.root:
            self.root = Node(key, value)
            return

        current = self.root

        while True:
            if key < current.key:
                if current.left:
                    current = current.left
                else:
                    current.left = Node(key, value, parent=current)
                    self._splay(current.left)
                    break
            elif key > current.key:
                if current.right:
                    current = current.right
                else:
                    current.right = Node(key, value, parent=current)
                    self._splay(current.right)
                    break
            else:
                current.value = value
                self._splay(current)
                break

    def find(self, key):
        current = self.root

        while current:
            if key < current.key:
                current = current.left
            elif key > current.key:
                current = current.right
            else:
                self._splay(current)
                return current.value

        return None


@lru_cache(maxsize=None)
def fibonacci_lru(n):
    if n < 2:
        return n
    return fibonacci_lru(n - 1) + fibonacci_lru(n - 2)


def fibonacci_splay(n, tree: SplayTree):
    for index in range(n + 1):
        if tree.find(index) is None:
            if index < 2:
                tree.insert(index, index)
            else:
                prev_value = tree.find(index - 1)
                prev_prev_value = tree.find(index - 2)
                tree.insert(index, prev_value + prev_prev_value)

    return tree.find(n)


if __name__ == "__main__":
    fib_indices = list(range(0, 951, 50))
    lru_durations = []
    splay_durations = []
    repeats = 100

    for index in fib_indices:
        duration_lru = (
            timeit.timeit(lambda: fibonacci_lru(index), number=repeats) / repeats
        )
        lru_durations.append(duration_lru)

        def measure_splay():
            tree = SplayTree()
            return fibonacci_splay(index, tree)

        duration_splay = timeit.timeit(measure_splay, number=repeats) / repeats
        splay_durations.append(duration_splay)

    results = pd.DataFrame(
        {
            "n": fib_indices,
            "LRU Cache Time (s)": lru_durations,
            "Splay Tree Time (s)": splay_durations,
        }
    )
    print(results.to_string(index=False))

    plt.figure(figsize=(10, 6))
    plt.plot(fib_indices, lru_durations, marker="o", label="LRU Cache")
    plt.plot(fib_indices, splay_durations, marker="x", label="Splay Tree")
    plt.xlabel("Число Фібоначчі (n)")
    plt.ylabel("Середній час виконання (с)")
    plt.title("Порівняння часу виконання Fibonacci: LRU Cache та Splay Tree")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()
