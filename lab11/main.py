def choose_symbol(votes):
    if len(votes) == 0:
        return "?"

    counts = {}
    for station, symbol in votes:
        counts[symbol] = counts.get(symbol, 0) + 1

    best_symbol = max(counts, key=counts.get)
    if counts[best_symbol] * 2 > len(votes):
        return best_symbol
    return "?"


def main():
    h, w, n = map(int, input().split())

    grouped = {}
    for i in range(n):
        parts = input().split()
        row = int(parts[0])
        col = int(parts[1])
        station = parts[2]
        symbol = parts[3]

        coord = (row, col)
        if coord not in grouped:
            grouped[coord] = set()
        grouped[coord].add((station, symbol))

    pixels = []
    for r in range(h):
        row_chars = ""
        for c in range(w):
            votes = grouped.get((r, c), set())
            symbol = choose_symbol(votes)
            row_chars += symbol
            pixels.append((r, c, symbol, len(votes)))
        print(row_chars)

    retry = list(filter(lambda p: p[2] == "?", pixels))
    if len(retry) == 0:
        print("Повторить: нет")
    else:
        print("Повторить:")
        ordered = sorted(retry, key=lambda p: (p[3], p[0], p[1]))
        for row, col, symbol, votes in ordered:
            print(row, col, votes)


if __name__ == "__main__":
    main()
