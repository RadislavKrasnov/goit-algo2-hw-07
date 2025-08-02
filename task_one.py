import random
import time


class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.prev = None
        self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head

        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node

        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        node.prev = None
        node.next = None

    def move_to_fron(self, node):
        if node is not self.head:
            self.remove(node)
            node.next = self.head

            if self.head:
                self.head.prev = node
            self.head = node

    def remove_last(self):
        if not self.tail:
            return None

        last = self.tail
        self.remove(last)

        return last


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_fron(node)

            return node.data[1]

        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_fron(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()

                if last:
                    del self.cache[last.data[0]]

            new_node = self.list.push(key, value)
            self.cache[key] = new_node


def range_sum_no_cache(array, left, right):
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    array[index] = value


def range_sum_with_cache(array, cache, left, right):
    key = (left, right)
    result = cache.get(key)

    if result == -1:
        result = sum(array[left : right + 1])
        cache.put(key, result)

    return result


def update_with_cache(array, cache, index, value):
    array[index] = value
    keys_to_invalidate = [key for key in cache.cache if key[0] <= index <= key[1]]

    for key in keys_to_invalidate:
        node = cache.cache.pop(key)
        cache.list.remove(node)


def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []

    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))

    return queries


def main():
    n = 100_000
    q = 50_000
    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    array_no_cache = array.copy()
    array_with_cache = array.copy()

    start = time.perf_counter()

    for op, a, b in queries:
        if op == "Range":
            range_sum_no_cache(array_no_cache, a, b)
        else:
            update_no_cache(array_no_cache, a, b)

    end = time.perf_counter()
    time_no_cache = end - start

    cache = LRUCache(capacity=1000)
    start = time.perf_counter()

    for op, a, b in queries:
        if op == "Range":
            range_sum_with_cache(array_with_cache, cache, a, b)
        else:
            update_with_cache(array_with_cache, cache, a, b)

    end = time.perf_counter()
    time_with_cache = end - start

    print(f"Без кешу : {time_no_cache:.2f} c")
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else float("inf")
    print(f"LRU-кеш : {time_with_cache:.2f} c (прискорення x{speedup:.1f})")


if __name__ == "__main__":
    main()
