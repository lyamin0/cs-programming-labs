import math

def analyze(levels, threshold):
    min_level = levels[0]
    max_level = levels[0]
    total_q = 0.0
    total_count = 0

    loud_count = 0
    first_loud = None
    last_loud = None

    cur_start = 0
    cur_len = 0
    cur_q = 0.0

    best_start = None
    best_end = None
    best_len = 0
    best_q = 0.0

    for i in range(len(levels)):
        level = levels[i]

        if level < min_level:
            min_level = level
        if level > max_level:
            max_level = level

        q = 10 ** (level / 10)
        total_q += q
        total_count += 1

        if level >= threshold:
            loud_count += 1
            if first_loud is None:
                first_loud = i
            last_loud = i

            if cur_len == 0:
                cur_start = i
            cur_len += 1
            cur_q += q

            if cur_len > best_len:
                best_len = cur_len
                best_start = cur_start
                best_end = i
                best_q = cur_q
        else:
            cur_len = 0
            cur_q = 0.0

    total_leq = 10 * math.log10(total_q / total_count)
    if best_len > 0:
        frag_leq = 10 * math.log10(best_q / best_len)
    else:
        frag_leq = None

    return (
        min_level,
        max_level,
        total_leq,
        loud_count,
        first_loud,
        last_loud,
        best_start,
        best_end,
        frag_leq,
    )

def main():
    threshold = float(input())
    line = input().strip()
    if line == '':
        print('Нет записи')
        return

    levels = list(map(float, line.split()))
    (
        min_level,
        max_level,
        total_leq,
        loud_count,
        first_loud,
        last_loud,
        best_start,
        best_end,
        frag_leq,
    ) = analyze(levels, threshold)

    print(f'Уровень: от {min_level:.1f} до {max_level:.1f} дБ')
    print(f'Эквивалентный уровень записи: {total_leq:.1f} дБ')
    print(f'Громких секунд: {loud_count}')
    if loud_count == 0:
        print('Первая громкая секунда: нет')
        print('Последняя громкая секунда: нет')
        print('Самый длинный фрагмент: нет')
        print('Эквивалентный уровень фрагмента: нет')
    else:
        print(f'Первая громкая секунда: {first_loud}')
        print(f'Последняя громкая секунда: {last_loud}')
        print(f'Самый длинный фрагмент: {best_start}-{best_end}')
        print(f'Эквивалентный уровень фрагмента: {frag_leq:.1f} дБ')

if __name__ == '__main__':
    main()
