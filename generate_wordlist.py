import itertools
import os

base_dir = '.'

def read_lines(filename):
    path = os.path.join(base_dir, filename)
    if not os.path.exists(path):
        print(f"  [!] Archivo no encontrado: {filename}")
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip() and not line.startswith('#')]

SYMBOLS    = read_lines('config_symbols.txt')
SEPARATORS = read_lines('config_separators.txt')

_date_raw   = read_lines('date_formats.txt')
MONTHS      = _date_raw[:12]
DAYS        = _date_raw[12:43]
YEARS       = _date_raw[43:]
YEARS_SHORT = [y[2:] for y in YEARS if len(y) == 4]

SEQUENCES = read_lines('sequences.txt')

LEET_MAP = {'a':'4','e':'3','i':'1','o':'0','s':'5','t':'7','z':'2','g':'9','b':'8'}

def leet_full(w):
    return ''.join(LEET_MAP.get(c, c) for c in w.lower())

def leet_partial(w):
    variants = set()
    for char, repl in LEET_MAP.items():
        if char in w.lower():
            variants.add(w.lower().replace(char, repl))
            variants.add(w.capitalize().replace(char, repl))
    return variants

def truncations(word):
    variants = set()
    w = word.lower()
    for i in range(3, len(w)):
        variants.add(w[:i])
    if len(w) > 4: variants.add(w[:-1])
    if len(w) > 5: variants.add(w[:-2])
    return list(variants)

def abbreviations(word):
    variants = set()
    w = word.lower()
    parts = w.split()
    if len(parts) == 1:
        for n in range(2, min(5, len(w))):
            variants.add(w[:n].upper())
            variants.add(w[:n].lower())
            variants.add(w[:n].capitalize())
    if len(parts) > 1:
        initials = ''.join(p[0] for p in parts if p)
        variants.add(initials.upper())
        variants.add(initials.lower())
        variants.add(parts[0].capitalize() + parts[1][0].upper())
        joined = ''.join(parts)
        variants.add(joined)
        variants.add(joined.capitalize())
        variants.add(joined.upper())
        for n in range(2, min(5, len(parts[0]))):
            variants.add(parts[0][:n] + parts[1][:n])
            variants.add((parts[0][:n] + parts[1][:n]).capitalize())
    return list(variants)

def alternating(w):
    up   = ''.join(c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(w))
    down = ''.join(c.lower() if i % 2 == 0 else c.upper() for i, c in enumerate(w))
    return [up, down]

def get_casings(w):
    alts = alternating(w)
    return list(set([w.lower(), w.upper(), w.capitalize(), alts[0], alts[1]]))

def expand_word(word):
    w = word.strip().lower()
    if not w:
        return
    all_forms = set([w] + truncations(w) + abbreviations(w))
    for form in all_forms:
        for cased in get_casings(form):
            yield cased
            for seq in SEQUENCES:
                yield cased + seq
                yield seq + cased
            for year in YEARS:
                yield cased + year
                yield year + cased
            for year in YEARS_SHORT:
                yield cased + year
            for sym in SYMBOLS:
                yield cased + sym
                yield sym + cased
                yield cased + sym + sym
            for year in YEARS:
                for sym in SYMBOLS:
                    yield cased + year + sym
            for year in YEARS_SHORT:
                for sym in SYMBOLS:
                    yield cased + year + sym
            for seq in SEQUENCES:
                for sym in SYMBOLS:
                    yield cased + seq + sym
        for lp in leet_partial(form):
            yield lp
            for sym in SYMBOLS:
                yield lp + sym
            for year in YEARS[-10:]:
                yield lp + year
                for sym in SYMBOLS:
                    yield lp + year + sym

def generate_combos(list1, list2):
    for a, b in itertools.product(list1, list2):
        casings_a = get_casings(a)
        casings_b = get_casings(b)
        al = leet_full(a)
        bl = leet_full(b)
        for ca, cb in itertools.product(casings_a, casings_b):
            yield ca + cb
            for sep in SEPARATORS:
                yield ca + sep + cb
            for sym in SYMBOLS:
                yield ca + cb + sym
            for year in YEARS[-15:]:
                yield ca + cb + year
                for sym in SYMBOLS:
                    yield ca + cb + year + sym
            for seq in SEQUENCES[:8]:
                yield ca + cb + seq
        for ca, cb in itertools.product(casings_a[:2], casings_b[:2]):
            yield cb + ca
        yield al + bl
        yield al + b.capitalize()
        yield a.capitalize() + bl
        for sym in SYMBOLS:
            yield al + bl + sym
        for year in YEARS[-5:]:
            yield al + bl + year
        for ab_a in abbreviations(a)[:3]:
            for cb in casings_b[:3]:
                yield ab_a + cb
                for sym in SYMBOLS:
                    yield ab_a + cb + sym
                for year in YEARS[-5:]:
                    yield ab_a + cb + year
        for ab_b in abbreviations(b)[:3]:
            for ca in casings_a[:3]:
                yield ca + ab_b
                for sym in SYMBOLS:
                    yield ca + ab_b + sym

def generate_combos_truncated(list1, list2):
    for a, b in itertools.product(list1, list2):
        for ta in truncations(a)[:4]:
            for cb in get_casings(b)[:3]:
                yield ta + cb
                yield ta.capitalize() + cb
                for sym in SYMBOLS:
                    yield ta.capitalize() + cb + sym
                for year in YEARS[-5:]:
                    yield ta.capitalize() + cb + year
        for tb in truncations(b)[:4]:
            for ca in get_casings(a)[:3]:
                yield ca + tb
                yield ca + tb.capitalize()
        for ta in truncations(a)[:3]:
            for tb in truncations(b)[:3]:
                yield ta.capitalize() + tb.capitalize()
                for sym in SYMBOLS:
                    yield ta.capitalize() + tb.capitalize() + sym

def generate_dates(months, days, years):
    for m, d, y in itertools.product(months, days, years):
        y2 = y[2:] if len(y) == 4 else y
        for combo in [d+m+y, m+d+y, y+m+d, d+m+y2, m+d+y2, y2+d+m, m+y, y+m, m+y2]:
            yield combo
        for sep in SEPARATORS:
            yield d + sep + m + sep + y
            yield m + sep + d + sep + y

output_file = 'guate_wordlist.txt'
count = 0

def is_valid(word):
    return word and 3 <= len(word) <= 24

with open(output_file, 'w', encoding='utf-8') as f:

    def write(word):
        global count
        word = str(word).strip()
        if is_valid(word):
            f.write(word + '\n')
            count += 1

    all_bases = (
        read_lines('male_names.txt') +
        read_lines('female_names.txt') +
        read_lines('surnames.txt') +
        read_lines('teams.txt') +
        read_lines('cities.txt') +
        read_lines('cultural.txt') +
        read_lines('sequences.txt')
    )

    names         = read_lines('male_names.txt') + read_lines('female_names.txt')
    surnames_list = read_lines('surnames.txt')
    teams_list    = read_lines('teams.txt')
    places        = read_lines('cities.txt') + read_lines('cultural.txt')

    print("[*] Variaciones individuales...")
    for base in all_bases:
        for word in expand_word(base):
            write(word)

    print("[*] Nombres + Apellidos...")
    for combo in generate_combos(names, surnames_list):
        write(combo)

    print("[*] Nombres truncados + Apellidos...")
    for combo in generate_combos_truncated(names, surnames_list):
        write(combo)

    print("[*] Apellido + Apellido...")
    for combo in generate_combos(surnames_list[:80], surnames_list[:80]):
        write(combo)

    print("[*] Lugares + Secuencias...")
    for combo in generate_combos(places, SEQUENCES):
        write(combo)

    print("[*] Equipos + Secuencias...")
    for combo in generate_combos(teams_list, SEQUENCES):
        write(combo)

    print("[*] Nombres + Equipos...")
    for combo in generate_combos(names[:80], teams_list):
        write(combo)

    print("[*] Fechas...")
    for date in generate_dates(MONTHS, DAYS, YEARS):
        write(date)
        for sym in SYMBOLS:
            write(date + sym)

    print("[*] Nombres + Fechas...")
    short_dates = [m + y for m in MONTHS for y in YEARS[-10:]] + YEARS[-10:]
    for name in names[:80]:
        for date in short_dates[:40]:
            for cased in get_casings(name)[:3]:
                write(cased + date)
                write(date + cased)
                for sym in SYMBOLS:
                    write(cased + date + sym)
            write(leet_full(name) + date)
            for ab in abbreviations(name)[:2]:
                write(ab + date)
                for sym in SYMBOLS:
                    write(ab + date + sym)
            for tr in truncations(name)[:3]:
                write(tr.capitalize() + date)
                for sym in SYMBOLS:
                    write(tr.capitalize() + date + sym)

    print("[*] Equipos + Fechas...")
    for team in teams_list:
        for date in short_dates[:30]:
            for cased in get_casings(team)[:3]:
                write(cased + date)
                for sym in SYMBOLS:
                    write(cased + date + sym)
            for ab in abbreviations(team)[:2]:
                write(ab + date)
                for sym in SYMBOLS:
                    write(ab + date + sym)

print(f"\n[+] Wordlist generada : {output_file}")
print(f"[+] Entradas totales  : {count:,}")
print(f"[+] Tamaño aprox.     : {count * 10 / 1024 / 1024:.1f} MB")
