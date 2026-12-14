def selection_sort(hooks):
    n = len(hooks)
    for i in range(n - 1):
        min_index = i
        for j in range(i + 1, n):
            if hooks[j][1] < hooks[min_index][1]:
                min_index = j
        if min_index != i:
            hooks[i], hooks[min_index] = hooks[min_index], hooks[i]


def place_paintings(hooks, k, distance):
    chosen = [hooks[0]]
    last_coord = hooks[0][1]
    for i in range(1, len(hooks)):
        if len(chosen) == k:
            break
        if hooks[i][1] - last_coord >= distance:
            chosen.append(hooks[i])
            last_coord = hooks[i][1]
    return chosen


def find_max_distance(hooks, k):
    low = 0
    high = hooks[-1][1] - hooks[0][1] + 1
    while high - low > 1:
        middle = (low + high) // 2
        if len(place_paintings(hooks, k, middle)) == k:
            low = middle
        else:
            high = middle
    return low


def main():
    n, k = map(int, input().split())
    hooks = []
    for i in range(n):
        label, coord = input().split()
        hooks.append((label, int(coord)))

    selection_sort(hooks)
    best_distance = find_max_distance(hooks, k)
    plan = place_paintings(hooks, k, best_distance)

    print("Расстояние:", best_distance, "см")
    for label, coord in plan:
        print(label, coord)


if __name__ == "__main__":
    main()
