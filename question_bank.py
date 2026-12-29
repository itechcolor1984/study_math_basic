# -*- coding: utf-8 -*-
"""
Bo sinh cau hoi (ngan hang cau hoi) mon Toan, Tieu hoc -> THCS -> THPT (lop 1 - 12).
Noi dung bam sat pham vi kien thuc chuong trinh Toan pho thong 2018 (sach Ket noi tri thuc).
Moi factory tra ve dict: {"content": str, "topic": str, "choices": [(text, is_correct), ...]}
"""
import math
import random


def vn_int(n):
    """Format so nguyen kieu Viet Nam: dau cham ngan hang nghin."""
    n = int(n)
    s = f"{abs(n):,}".replace(",", ".")
    return ("-" + s) if n < 0 else s


def vn_dec(x, digits=1):
    """Format so thap phan kieu Viet Nam: dau phay thap phan."""
    s = f"{x:.{digits}f}"
    if "." in s:
        whole, frac = s.split(".")
    else:
        whole, frac = s, "0"
    whole_fmt = f"{int(whole):,}".replace(",", ".")
    return f"{whole_fmt},{frac}"


def numeric_choices(rng, correct, spread=None, allow_negative=False, fmt=vn_int):
    """Sinh 3 phuong an nhieu (distractor) hop ly quanh dap an dung."""
    if spread is None:
        spread = max(2, int(abs(correct) * 0.25) + 2)
    seen = {correct}
    distractors = []
    tries = 0
    while len(distractors) < 3 and tries < 200:
        tries += 1
        delta = rng.choice([-1, 1]) * rng.randint(1, spread)
        val = correct + delta
        if not allow_negative and val < 0:
            continue
        if val in seen:
            continue
        seen.add(val)
        distractors.append(val)
    while len(distractors) < 3:
        candidate = correct + len(distractors) + 1
        if candidate not in seen:
            seen.add(candidate)
            distractors.append(candidate)
    options = [correct] + distractors
    rng.shuffle(options)
    return [(fmt(v), v == correct) for v in options]


def text_choices(rng, correct, wrong_pool):
    """Sinh 4 phuong an dang text (khong phai so) tu 1 dap an dung + danh sach nhieu cho."""
    wrongs = [w for w in wrong_pool if w != correct]
    rng.shuffle(wrongs)
    options = [correct] + wrongs[:3]
    rng.shuffle(options)
    return [(o, o == correct) for o in options]


# =====================================================================
# LOP 1
# =====================================================================
def g1_add_within20(rng):
    a = rng.randint(1, 15)
    b = rng.randint(1, 20 - a)
    correct = a + b
    return {
        "content": f"{a} + {b} = ?",
        "topic": "Cộng trong phạm vi 20",
        "choices": numeric_choices(rng, correct, spread=4),
    }


def g1_sub_within20(rng):
    a = rng.randint(1, 20)
    b = rng.randint(0, a)
    correct = a - b
    return {
        "content": f"{a} - {b} = ?",
        "topic": "Trừ trong phạm vi 20",
        "choices": numeric_choices(rng, correct, spread=4),
    }


def g1_add_within100(rng):
    a = rng.randint(10, 80)
    b = rng.randint(1, 100 - a)
    correct = a + b
    return {
        "content": f"{a} + {b} = ?",
        "topic": "Cộng trong phạm vi 100",
        "choices": numeric_choices(rng, correct, spread=6),
    }


def g1_compare(rng):
    a = rng.randint(0, 100)
    b = rng.randint(0, 100)
    while b == a:
        b = rng.randint(0, 100)
    bigger = max(a, b)
    fake1 = bigger + rng.randint(1, 5)
    fake2 = min(a, b) - rng.randint(1, 3) if min(a, b) > 3 else bigger + rng.randint(6, 9)
    options = list({a, b, fake1, fake2 if fake2 >= 0 else bigger + 7})
    while len(options) < 4:
        options.append(bigger + len(options) + 10)
    options = options[:4]
    if bigger not in options:
        options[0] = bigger
    return {
        "content": f"Trong hai số {a} và {b}, số nào lớn hơn?",
        "topic": "So sánh số",
        "choices": [(vn_int(o), o == bigger) for o in options],
    }


def g1_next_prev(rng):
    n = rng.randint(2, 98)
    if rng.random() < 0.5:
        correct = n + 1
        content = f"Số liền sau của {n} là số nào?"
    else:
        correct = n - 1
        content = f"Số liền trước của {n} là số nào?"
    return {
        "content": content,
        "topic": "Thứ tự số",
        "choices": numeric_choices(rng, correct, spread=3),
    }


def g1_shapes(rng):
    items = [
        ("Hình có 3 cạnh và 3 góc là hình gì?", "Hình tam giác", ["Hình vuông", "Hình tròn", "Hình chữ nhật"]),
        ("Hình có 4 cạnh bằng nhau và 4 góc vuông là hình gì?", "Hình vuông", ["Hình tròn", "Hình tam giác", "Hình chữ nhật"]),
        ("Hình không có cạnh và không có góc là hình gì?", "Hình tròn", ["Hình vuông", "Hình tam giác", "Hình chữ nhật"]),
        ("Hình có 4 cạnh, từng đôi một bằng nhau, có 4 góc vuông là hình gì?", "Hình chữ nhật", ["Hình tròn", "Hình tam giác", "Hình vuông"]),
    ]
    content, correct, wrongs = rng.choice(items)
    return {
        "content": content,
        "topic": "Hình học - nhận dạng hình",
        "choices": text_choices(rng, correct, wrongs),
    }


def g1_word_problem(rng):
    names = ["Lan", "Minh", "An", "Hoa", "Bình", "Nam"]
    name = rng.choice(names)
    if rng.random() < 0.5:
        a = rng.randint(2, 15)
        b = rng.randint(1, 10)
        correct = a + b
        content = f"{name} có {a} cái kẹo, mẹ cho thêm {b} cái kẹo nữa. Hỏi {name} có tất cả bao nhiêu cái kẹo?"
    else:
        a = rng.randint(5, 18)
        b = rng.randint(1, a)
        correct = a - b
        content = f"Trên cây có {a} con chim, có {b} con bay đi. Hỏi trên cây còn lại bao nhiêu con chim?"
    return {
        "content": content,
        "topic": "Toán có lời văn",
        "choices": numeric_choices(rng, correct, spread=4),
    }


def g1_clock(rng):
    hour = rng.randint(1, 12)
    return {
        "content": f"Kim ngắn chỉ vào số {hour}, kim dài chỉ vào số 12. Đồng hồ đang chỉ mấy giờ?",
        "topic": "Xem giờ đúng",
        "choices": text_choices(
            rng, f"{hour} giờ", [f"{h} giờ" for h in range(1, 13) if h != hour][:6]
        ),
    }


GRADE1_FACTORIES = [
    g1_add_within20, g1_sub_within20, g1_add_within100,
    g1_compare, g1_next_prev, g1_shapes, g1_word_problem, g1_clock,
]


# =====================================================================
# LOP 2
# =====================================================================
def g2_add_within1000(rng):
    a = rng.randint(100, 800)
    b = rng.randint(10, 999 - a)
    correct = a + b
    return {
        "content": f"{a} + {b} = ?",
        "topic": "Cộng trong phạm vi 1000",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g2_sub_within1000(rng):
    a = rng.randint(100, 999)
    b = rng.randint(10, a)
    correct = a - b
    return {
        "content": f"{a} - {b} = ?",
        "topic": "Trừ trong phạm vi 1000",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g2_multiply_table(rng):
    a = rng.randint(2, 5)
    b = rng.randint(1, 10)
    correct = a * b
    return {
        "content": f"{a} × {b} = ?",
        "topic": "Bảng nhân 2, 3, 4, 5",
        "choices": numeric_choices(rng, correct, spread=8),
    }


def g2_divide_table(rng):
    divisor = rng.randint(2, 5)
    quotient = rng.randint(1, 10)
    dividend = divisor * quotient
    return {
        "content": f"{dividend} : {divisor} = ?",
        "topic": "Bảng chia 2, 3, 4, 5",
        "choices": numeric_choices(rng, quotient, spread=4),
    }


def g2_compare(rng):
    a = rng.randint(0, 1000)
    b = rng.randint(0, 1000)
    while b == a:
        b = rng.randint(0, 1000)
    bigger = max(a, b)
    options = {a, b}
    while len(options) < 4:
        options.add(bigger + rng.randint(1, 50))
    options = list(options)[:4]
    if bigger not in options:
        options[0] = bigger
    return {
        "content": f"Số nào lớn hơn trong hai số {a} và {b}?",
        "topic": "So sánh số trong phạm vi 1000",
        "choices": [(vn_int(o), o == bigger) for o in options],
    }


def g2_length_word(rng):
    a = rng.randint(20, 80)
    b = rng.randint(10, 60)
    correct = a + b
    return {
        "content": f"Một đoạn dây dài {a} cm, một đoạn dây khác dài {b} cm. Hỏi hai đoạn dây dài tất cả bao nhiêu xăng-ti-mét?",
        "topic": "Đo độ dài",
        "choices": numeric_choices(rng, correct, spread=8),
    }


def g2_weight_word(rng):
    a = rng.randint(5, 40)
    b = rng.randint(3, 30)
    correct = a + b
    return {
        "content": f"Túi gạo thứ nhất nặng {a} kg, túi gạo thứ hai nặng {b} kg. Hỏi hai túi gạo nặng tất cả bao nhiêu ki-lô-gam?",
        "topic": "Đo khối lượng",
        "choices": numeric_choices(rng, correct, spread=6),
    }


def g2_clock_half(rng):
    hour = rng.randint(1, 12)
    return {
        "content": f"Đồng hồ chỉ {hour} giờ 30 phút thì kim dài chỉ vào số nào?",
        "topic": "Xem giờ",
        "choices": text_choices(rng, "6", ["3", "9", "12", "1"]),
    }


def g2_multiply_word(rng):
    a = rng.randint(2, 9)
    b = rng.randint(2, 8)
    correct = a * b
    return {
        "content": f"Mỗi hộp có {a} cái bút. Hỏi {b} hộp như vậy có tất cả bao nhiêu cái bút?",
        "topic": "Toán có lời văn (nhân)",
        "choices": numeric_choices(rng, correct, spread=6),
    }


def g2_divide_word(rng):
    n = rng.randint(2, 5)
    each = rng.randint(2, 9)
    total = n * each
    return {
        "content": f"Có {total} cái bánh chia đều cho {n} bạn. Hỏi mỗi bạn được mấy cái bánh?",
        "topic": "Toán có lời văn (chia)",
        "choices": numeric_choices(rng, each, spread=4),
    }


def g2_quadrilateral(rng):
    items = [
        ("Hình tứ giác có tất cả bao nhiêu cạnh?", "4 cạnh", ["3 cạnh", "5 cạnh", "6 cạnh"]),
        ("Hình tứ giác có tất cả bao nhiêu góc?", "4 góc", ["3 góc", "5 góc", "2 góc"]),
    ]
    content, correct, wrongs = rng.choice(items)
    return {
        "content": content,
        "topic": "Hình học",
        "choices": text_choices(rng, correct, wrongs),
    }


GRADE2_FACTORIES = [
    g2_add_within1000, g2_sub_within1000, g2_multiply_table, g2_divide_table,
    g2_compare, g2_length_word, g2_weight_word, g2_clock_half,
    g2_multiply_word, g2_divide_word, g2_quadrilateral,
]


# =====================================================================
# LOP 3
# =====================================================================
def g3_multiply_table9(rng):
    a = rng.randint(2, 9)
    b = rng.randint(2, 9)
    correct = a * b
    return {
        "content": f"{a} × {b} = ?",
        "topic": "Bảng nhân (đến 9)",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g3_multiply_multidigit(rng):
    a = rng.randint(11, 300)
    b = rng.randint(2, 9)
    correct = a * b
    return {
        "content": f"{a} × {b} = ?",
        "topic": "Nhân số có nhiều chữ số với số có một chữ số",
        "choices": numeric_choices(rng, correct, spread=30),
    }


def g3_divide_exact(rng):
    divisor = rng.randint(2, 9)
    quotient = rng.randint(11, 200)
    dividend = divisor * quotient
    return {
        "content": f"{dividend} : {divisor} = ?",
        "topic": "Chia số có nhiều chữ số cho số có một chữ số",
        "choices": numeric_choices(rng, quotient, spread=15),
    }


def g3_add_sub_large(rng):
    a = rng.randint(1000, 90000)
    b = rng.randint(1000, 99999 - a) if a < 99999 else 100
    if rng.random() < 0.5:
        correct = a + b
        content = f"{a} + {b} = ?"
    else:
        a, b = max(a, b), min(a, b)
        correct = a - b
        content = f"{a} - {b} = ?"
    return {
        "content": content,
        "topic": "Cộng trừ số trong phạm vi 100000",
        "choices": numeric_choices(rng, correct, spread=200),
    }


def g3_rectangle_perimeter(rng):
    length = rng.randint(6, 30)
    width = rng.randint(2, length - 1)
    correct = (length + width) * 2
    return {
        "content": f"Một hình chữ nhật có chiều dài {length} cm, chiều rộng {width} cm. Tính chu vi hình chữ nhật đó.",
        "topic": "Chu vi hình chữ nhật",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g3_square_perimeter(rng):
    side = rng.randint(3, 25)
    correct = side * 4
    return {
        "content": f"Một hình vuông có cạnh dài {side} cm. Tính chu vi hình vuông đó.",
        "topic": "Chu vi hình vuông",
        "choices": numeric_choices(rng, correct, spread=8),
    }


def g3_fraction_shaded(rng):
    n = rng.choice([3, 4, 5, 6, 8])
    k = rng.randint(1, n - 1)
    correct = f"{k}/{n}"
    fakes = set()
    while len(fakes) < 3:
        kk = rng.randint(1, n - 1)
        nn = rng.choice([n, n + 1, n - 1 if n > 2 else n + 2])
        cand = f"{kk}/{nn}"
        if cand != correct:
            fakes.add(cand)
    return {
        "content": f"Một hình được chia thành {n} phần bằng nhau, tô màu {k} phần. Hỏi phần đã tô màu là bao nhiêu?",
        "topic": "Làm quen với phân số",
        "choices": text_choices(rng, correct, list(fakes)),
    }


def g3_fraction_compare(rng):
    n = rng.choice([4, 5, 6, 7, 8, 9])
    a = rng.randint(1, n - 1)
    b = rng.randint(1, n - 1)
    while b == a:
        b = rng.randint(1, n - 1)
    bigger = max(a, b)
    return {
        "content": f"Phân số nào lớn hơn: {a}/{n} hay {b}/{n}?",
        "topic": "So sánh phân số",
        "choices": text_choices(rng, f"{bigger}/{n}", [f"{min(a,b)}/{n}", f"{a}/{n+1}", f"{b}/{n-1 if n>2 else n+2}"]),
    }


def g3_unit_convert(rng):
    units = [("km", "m", 1000), ("m", "cm", 100), ("kg", "g", 1000), ("m", "dm", 10)]
    big, small, factor = rng.choice(units)
    n = rng.randint(1, 9)
    correct = n * factor
    return {
        "content": f"{n} {big} = ? {small}",
        "topic": "Đổi đơn vị đo",
        "choices": numeric_choices(rng, correct, spread=max(50, factor // 2)),
    }


def g3_word_multistep(rng):
    a = rng.randint(50, 300)
    b = rng.randint(10, a - 5)
    c = rng.randint(10, 100)
    correct = a - b + c
    return {
        "content": f"Một cửa hàng có {a} kg gạo, đã bán {b} kg. Sau đó nhập thêm {c} kg gạo nữa. Hỏi cửa hàng còn lại bao nhiêu ki-lô-gam gạo?",
        "topic": "Toán có lời văn nhiều bước",
        "choices": numeric_choices(rng, correct, spread=20),
    }


def g3_clock_minute(rng):
    hour = rng.randint(1, 11)
    minute = rng.choice([5, 10, 15, 20, 25, 35, 40, 45, 50])
    return {
        "content": f"Đồng hồ chỉ {hour} giờ {minute} phút. Hỏi còn bao nhiêu phút nữa thì đến {hour + 1} giờ?",
        "topic": "Xem giờ, phút",
        "choices": numeric_choices(rng, 60 - minute, spread=10),
    }


GRADE3_FACTORIES = [
    g3_multiply_table9, g3_multiply_multidigit, g3_divide_exact, g3_add_sub_large,
    g3_rectangle_perimeter, g3_square_perimeter, g3_fraction_shaded,
    g3_fraction_compare, g3_unit_convert, g3_word_multistep, g3_clock_minute,
]


# =====================================================================
# LOP 4
# =====================================================================
def g4_add_sub_large(rng):
    a = rng.randint(100000, 9000000)
    b = rng.randint(10000, 8000000)
    if rng.random() < 0.5:
        correct = a + b
        content = f"{a} + {b} = ?"
    else:
        a, b = max(a, b), min(a, b)
        correct = a - b
        content = f"{a} - {b} = ?"
    return {
        "content": content,
        "topic": "Cộng trừ số có nhiều chữ số",
        "choices": numeric_choices(rng, correct, spread=5000),
    }


def g4_multiply_2digit(rng):
    a = rng.randint(11, 99)
    b = rng.randint(11, 99)
    correct = a * b
    return {
        "content": f"{a} × {b} = ?",
        "topic": "Nhân với số có hai chữ số",
        "choices": numeric_choices(rng, correct, spread=200),
    }


def g4_divide_multidigit(rng):
    divisor = rng.randint(11, 90)
    quotient = rng.randint(11, 200)
    dividend = divisor * quotient
    return {
        "content": f"{dividend} : {divisor} = ?",
        "topic": "Chia cho số có hai chữ số",
        "choices": numeric_choices(rng, quotient, spread=20),
    }


def g4_compare_large(rng):
    a = rng.randint(10000, 9999999)
    b = rng.randint(10000, 9999999)
    while b == a:
        b = rng.randint(10000, 9999999)
    bigger = max(a, b)
    options = {a, b, bigger + rng.randint(1, 1000), bigger - rng.randint(1, 1000) if bigger > 2000 else bigger + 2000}
    options = list(options)[:4]
    if bigger not in options:
        options[0] = bigger
    return {
        "content": f"Trong hai số {vn_int(a)} và {vn_int(b)}, số nào lớn hơn?",
        "topic": "So sánh số lớn",
        "choices": [(vn_int(o), o == bigger) for o in options],
    }


def g4_fraction_add(rng):
    n = rng.choice([5, 6, 7, 8, 9])
    a = rng.randint(1, n - 2)
    b = rng.randint(1, n - a - 1) if n - a - 1 >= 1 else 1
    correct = f"{a + b}/{n}"
    return {
        "content": f"{a}/{n} + {b}/{n} = ?",
        "topic": "Cộng phân số cùng mẫu số",
        "choices": text_choices(rng, correct, [f"{a+b+1}/{n}", f"{a+b}/{n+1}", f"{a+b-1 if a+b>1 else a+b+2}/{n}"]),
    }


def g4_fraction_compare_unit(rng):
    pairs = [(2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (2, 7), (3, 8), (1, 6)]
    a, b = rng.choice(pairs)
    smaller_denom = min(a, b)
    bigger_fraction = f"1/{smaller_denom}"
    return {
        "content": f"Trong hai phân số 1/{a} và 1/{b}, phân số nào lớn hơn?",
        "topic": "So sánh phân số",
        "choices": text_choices(rng, bigger_fraction, [f"1/{max(a,b)}", f"{a}/{b}", f"{b}/{a}"]),
    }


def g4_rectangle_area(rng):
    length = rng.randint(6, 40)
    width = rng.randint(2, length - 1)
    correct = length * width
    return {
        "content": f"Một hình chữ nhật có chiều dài {length} cm, chiều rộng {width} cm. Tính diện tích hình chữ nhật đó.",
        "topic": "Diện tích hình chữ nhật",
        "choices": numeric_choices(rng, correct, spread=30),
    }


def g4_square_area(rng):
    side = rng.randint(4, 30)
    correct = side * side
    return {
        "content": f"Một hình vuông có cạnh dài {side} cm. Tính diện tích hình vuông đó.",
        "topic": "Diện tích hình vuông",
        "choices": numeric_choices(rng, correct, spread=20),
    }


def g4_average(rng):
    a = rng.randint(10, 100)
    b = rng.randint(10, 100)
    if (a + b) % 2 != 0:
        b += 1
    correct = (a + b) // 2
    return {
        "content": f"Trung bình cộng của hai số {a} và {b} là bao nhiêu?",
        "topic": "Trung bình cộng",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g4_sum_diff(rng):
    half_sum = rng.randint(30, 200)
    half_diff = rng.randint(1, half_sum - 1)
    s = half_sum * 2
    d = half_diff * 2
    bigger = half_sum + half_diff
    return {
        "content": f"Tổng của hai số là {s}, hiệu của hai số là {d}. Tìm số lớn.",
        "topic": "Tìm hai số biết tổng và hiệu",
        "choices": numeric_choices(rng, bigger, spread=15),
    }


def g4_decimal_intro(rng):
    k = rng.randint(1, 9)
    correct = f"0,{k}"
    return {
        "content": f"Phân số {k}/10 viết dưới dạng số thập phân là số nào?",
        "topic": "Giới thiệu số thập phân",
        "choices": text_choices(rng, correct, [f"0,{(k+1)%10 or 1}", f"{k},0", f"0,0{k}"]),
    }


GRADE4_FACTORIES = [
    g4_add_sub_large, g4_multiply_2digit, g4_divide_multidigit, g4_compare_large,
    g4_fraction_add, g4_fraction_compare_unit, g4_rectangle_area, g4_square_area,
    g4_average, g4_sum_diff, g4_decimal_intro,
]


# =====================================================================
# LOP 5
# =====================================================================
def g5_decimal_add_sub(rng):
    a = round(rng.uniform(1, 90), 1)
    b = round(rng.uniform(1, 90), 1)
    if rng.random() < 0.5:
        correct = round(a + b, 1)
        content = f"{vn_dec(a)} + {vn_dec(b)} = ?"
    else:
        a, b = max(a, b), min(a, b)
        correct = round(a - b, 1)
        content = f"{vn_dec(a)} - {vn_dec(b)} = ?"
    seen = {correct}
    distractors = []
    while len(distractors) < 3:
        val = round(correct + rng.choice([-1, 1]) * rng.uniform(0.5, 5), 1)
        if val < 0 or val in seen:
            continue
        seen.add(val)
        distractors.append(val)
    options = [correct] + distractors
    rng.shuffle(options)
    return {
        "content": content,
        "topic": "Cộng trừ số thập phân",
        "choices": [(vn_dec(v), v == correct) for v in options],
    }


def g5_decimal_multiply(rng):
    a = round(rng.uniform(1, 50), 1)
    b = rng.choice([10, 100])
    correct = round(a * b, 1)
    wrong_set = {round(a * (10 if b == 100 else 100), 1), round(a, 1), round(a * b + 10, 1)}
    options = [correct] + [w for w in wrong_set if w != correct][:3]
    while len(options) < 4:
        options.append(round(correct + len(options) * 7 + 3, 1))
    rng.shuffle(options)
    return {
        "content": f"{vn_dec(a)} × {b} = ?",
        "topic": "Nhân số thập phân với 10, 100",
        "choices": [(vn_dec(v), v == correct) for v in options],
    }


def g5_percentage_of(rng):
    p = rng.choice([5, 10, 20, 25, 50])
    candidates = [40, 60, 80, 100, 120, 200, 240, 400]
    valid = [n for n in candidates if (n * p) % 100 == 0]
    n = rng.choice(valid)
    correct = n * p // 100
    return {
        "content": f"Tìm {p}% của {n}.",
        "topic": "Tỉ số phần trăm",
        "choices": numeric_choices(rng, correct, spread=max(5, correct // 4)),
    }


def g5_percentage_word(rng):
    n_options = [20, 30, 40, 50]
    p_options = [20, 40, 50, 60]
    pairs = [(n, p) for n in n_options for p in p_options if (n * p) % 100 == 0]
    n, p = rng.choice(pairs)
    correct = n * p // 100
    return {
        "content": f"Một lớp có {n} học sinh, trong đó số học sinh nữ chiếm {p}% số học sinh cả lớp. Hỏi lớp đó có bao nhiêu học sinh nữ?",
        "topic": "Toán phần trăm",
        "choices": numeric_choices(rng, correct, spread=6),
    }


def g5_triangle_area(rng):
    base = rng.randint(6, 40)
    valid_heights = [h for h in range(2, 30) if (base * h) % 2 == 0]
    height = rng.choice(valid_heights)
    correct = base * height // 2
    return {
        "content": f"Một hình tam giác có đáy {base} cm, chiều cao {height} cm. Tính diện tích hình tam giác đó.",
        "topic": "Diện tích hình tam giác",
        "choices": numeric_choices(rng, correct, spread=20),
    }


def g5_trapezoid_area(rng):
    a = rng.randint(6, 20)
    b = rng.randint(6, 20)
    valid_heights = [h for h in range(2, 20) if ((a + b) * h) % 2 == 0]
    height = rng.choice(valid_heights)
    correct = (a + b) * height // 2
    return {
        "content": f"Một hình thang có hai đáy là {a} cm và {b} cm, chiều cao {height} cm. Tính diện tích hình thang đó.",
        "topic": "Diện tích hình thang",
        "choices": numeric_choices(rng, correct, spread=25),
    }


def g5_box_volume(rng):
    l = rng.randint(3, 15)
    w = rng.randint(2, 12)
    h = rng.randint(2, 10)
    correct = l * w * h
    return {
        "content": f"Một hình hộp chữ nhật có chiều dài {l} cm, chiều rộng {w} cm, chiều cao {h} cm. Tính thể tích hình hộp chữ nhật đó.",
        "topic": "Thể tích hình hộp chữ nhật",
        "choices": numeric_choices(rng, correct, spread=max(30, correct // 5)),
    }


def g5_cube_volume(rng):
    side = rng.randint(2, 12)
    correct = side ** 3
    return {
        "content": f"Một hình lập phương có cạnh dài {side} cm. Tính thể tích hình lập phương đó.",
        "topic": "Thể tích hình lập phương",
        "choices": numeric_choices(rng, correct, spread=max(20, correct // 4)),
    }


def g5_speed(rng):
    t = rng.randint(2, 6)
    v = rng.choice([30, 35, 40, 45, 50, 60])
    s = t * v
    kind = rng.choice(["v", "s", "t"])
    if kind == "v":
        return {
            "content": f"Một ô tô đi được quãng đường {s} km trong {t} giờ. Tính vận tốc trung bình của ô tô.",
            "topic": "Toán chuyển động đều",
            "choices": numeric_choices(rng, v, spread=10),
        }
    elif kind == "s":
        return {
            "content": f"Một ô tô đi với vận tốc {v} km/giờ trong {t} giờ. Tính quãng đường ô tô đi được.",
            "topic": "Toán chuyển động đều",
            "choices": numeric_choices(rng, s, spread=20),
        }
    else:
        return {
            "content": f"Một ô tô đi quãng đường {s} km với vận tốc {v} km/giờ. Hỏi ô tô đi hết quãng đường đó trong bao nhiêu giờ?",
            "topic": "Toán chuyển động đều",
            "choices": numeric_choices(rng, t, spread=3),
        }


def g5_map_scale(rng):
    k = rng.choice([1000, 2000, 5000, 10000])
    d = rng.randint(2, 9)
    correct_cm = d * k
    if correct_cm % 100000 == 0:
        big = correct_cm // 100000
        text = f"{vn_int(big)} km"
        wrongs = [f"{vn_int(big + 1)} km", f"{vn_int(correct_cm // 1000)} m", f"{vn_int(big - 1) if big > 1 else 9} km"]
    elif correct_cm % 100 == 0:
        med = correct_cm // 100
        text = f"{vn_int(med)} m"
        wrongs = [f"{vn_int(med + 10)} m", f"{vn_int(correct_cm // 10)} dm", f"{vn_int(correct_cm)} cm"]
    else:
        text = f"{vn_int(correct_cm)} cm"
        wrongs = [f"{vn_int(correct_cm + 100)} cm", f"{vn_int(correct_cm - 50)} cm", f"{vn_int(correct_cm * 2)} cm"]
    return {
        "content": f"Trên bản đồ tỉ lệ 1 : {vn_int(k)}, khoảng cách đo được giữa hai điểm là {d} cm. Tính khoảng cách thực tế giữa hai điểm đó.",
        "topic": "Tỉ lệ bản đồ",
        "choices": text_choices(rng, text, wrongs),
    }


def g5_compare_decimal(rng):
    a = round(rng.uniform(1, 100), 2)
    b = round(rng.uniform(1, 100), 2)
    while abs(a - b) < 0.05:
        b = round(rng.uniform(1, 100), 2)
    bigger = max(a, b)
    smaller = min(a, b)
    return {
        "content": f"Trong hai số {vn_dec(a, 2)} và {vn_dec(b, 2)}, số nào lớn hơn?",
        "topic": "So sánh số thập phân",
        "choices": text_choices(
            rng,
            vn_dec(bigger, 2),
            [vn_dec(smaller, 2), vn_dec(bigger + 0.3, 2), vn_dec(bigger - 0.2, 2) if bigger > 0.2 else vn_dec(bigger + 0.5, 2)],
        ),
    }


GRADE5_FACTORIES = [
    g5_decimal_add_sub, g5_decimal_multiply, g5_percentage_of, g5_percentage_word,
    g5_triangle_area, g5_trapezoid_area, g5_box_volume, g5_cube_volume,
    g5_speed, g5_map_scale, g5_compare_decimal,
]


# =====================================================================
# LOP 6
# =====================================================================
def g6_integer_add_sub(rng):
    a = rng.randint(-50, 50)
    b = rng.randint(-50, 50)
    if rng.random() < 0.5:
        correct = a + b
        content = f"({a}) + ({b}) = ?"
    else:
        correct = a - b
        content = f"({a}) - ({b}) = ?"
    return {
        "content": content,
        "topic": "Số nguyên",
        "choices": numeric_choices(rng, correct, spread=8, allow_negative=True),
    }


def g6_integer_multiply(rng):
    a = rng.randint(-12, 12)
    b = rng.randint(-12, 12)
    correct = a * b
    return {
        "content": f"({a}) × ({b}) = ?",
        "topic": "Nhân số nguyên",
        "choices": numeric_choices(rng, correct, spread=15, allow_negative=True),
    }


def g6_integer_compare(rng):
    a = rng.randint(-50, 50)
    b = rng.randint(-50, 50)
    while b == a:
        b = rng.randint(-50, 50)
    bigger = max(a, b)
    options = {a, b}
    while len(options) < 4:
        options.add(bigger + rng.randint(1, 20) * rng.choice([-1, 1]))
    options = list(options)[:4]
    if bigger not in options:
        options[0] = bigger
    rng.shuffle(options)
    return {
        "content": f"Số nào lớn hơn trong hai số {a} và {b}?",
        "topic": "So sánh số nguyên",
        "choices": [(vn_int(o), o == bigger) for o in options],
    }


def g6_fraction_diff_denom_add(rng):
    m = rng.randint(2, 8)
    n = rng.randint(2, 8)
    while n == m:
        n = rng.randint(2, 8)
    a = rng.randint(1, m - 1)
    b = rng.randint(1, n - 1)
    num = a * n + b * m
    den = m * n
    correct = f"{num}/{den}"
    return {
        "content": f"{a}/{m} + {b}/{n} = ?",
        "topic": "Cộng phân số khác mẫu số",
        "choices": text_choices(rng, correct, [f"{a+b}/{m+n}", f"{num+1}/{den}", f"{num}/{den + m}"]),
    }


def g6_power_basic(rng):
    a = rng.randint(2, 6)
    n = rng.randint(2, 3)
    correct = a ** n
    return {
        "content": f"{a}^{n} = ?",
        "topic": "Lũy thừa với số mũ tự nhiên",
        "choices": numeric_choices(rng, correct, spread=max(5, correct // 3)),
    }


def g6_percentage_ratio(rng):
    b = rng.choice([20, 25, 40, 50, 80, 100])
    p = rng.choice([10, 20, 25, 50, 75])
    while (b * p) % 100 != 0:
        p = rng.choice([10, 20, 25, 50, 75])
    a = b * p // 100
    return {
        "content": f"Tỉ số phần trăm của {a} so với {b} là bao nhiêu?",
        "topic": "Tỉ số phần trăm",
        "choices": text_choices(rng, f"{p}%", [f"{p+10}%", f"{p-5 if p>5 else p+5}%", f"{p*2}%"]),
    }


def g6_angle_classify(rng):
    items = [
        (30, "góc nhọn"), (45, "góc nhọn"), (60, "góc nhọn"), (75, "góc nhọn"),
        (90, "góc vuông"),
        (120, "góc tù"), (100, "góc tù"), (150, "góc tù"),
        (180, "góc bẹt"),
    ]
    degree, correct = rng.choice(items)
    return {
        "content": f"Góc có số đo {degree}° là loại góc nào?",
        "topic": "Các loại góc",
        "choices": text_choices(rng, correct, ["góc nhọn", "góc vuông", "góc tù", "góc bẹt"]),
    }


def g6_integer_word_problem(rng):
    a = rng.randint(-10, 20)
    b = rng.randint(1, 15)
    if rng.random() < 0.5:
        correct = a + b
        content = f"Nhiệt độ lúc sáng là {a}°C, đến trưa tăng thêm {b}°C. Hỏi nhiệt độ lúc trưa là bao nhiêu độ C?"
    else:
        correct = a - b
        content = f"Nhiệt độ lúc sáng là {a}°C, đến tối giảm {b}°C. Hỏi nhiệt độ lúc tối là bao nhiêu độ C?"
    return {
        "content": content,
        "topic": "Toán có lời văn với số nguyên",
        "choices": numeric_choices(rng, correct, spread=6, allow_negative=True),
    }


GRADE6_FACTORIES = [
    g6_integer_add_sub, g6_integer_multiply, g6_integer_compare,
    g6_fraction_diff_denom_add, g6_power_basic, g6_percentage_ratio,
    g6_angle_classify, g6_integer_word_problem,
]


# =====================================================================
# LOP 7
# =====================================================================
def g7_power_product(rng):
    a = rng.randint(2, 5)
    m = rng.randint(2, 4)
    n = rng.randint(2, 4)
    correct = f"{a}^{m+n}"
    wrongs = [f"{a}^{m*n}", f"{a}^{m+n+1}", f"{a*2}^{m+n}"]
    return {
        "content": f"{a}^{m} × {a}^{n} = ?",
        "topic": "Nhân hai lũy thừa cùng cơ số",
        "choices": text_choices(rng, correct, wrongs),
    }


def g7_power_division(rng):
    a = rng.randint(2, 5)
    m = rng.randint(4, 8)
    n = rng.randint(1, m - 1)
    diff = m - n
    correct = f"{a}^{diff}"
    wrongs = [f"{a}^{diff+1}", f"{a}^{m+n}", f"{a}^{diff-1 if diff > 1 else diff+2}"]
    return {
        "content": f"{a}^{m} : {a}^{n} = ?",
        "topic": "Chia hai lũy thừa cùng cơ số",
        "choices": text_choices(rng, correct, wrongs),
    }


def g7_proportion_find_x(rng):
    a = rng.randint(2, 9)
    k = rng.randint(2, 6)
    b = a * k
    c = rng.randint(2, 9)
    x = b * c // a  # = k*c, luon nguyen
    return {
        "content": f"Tìm x biết: {a}/{b} = {c}/x",
        "topic": "Tỉ lệ thức",
        "choices": numeric_choices(rng, x, spread=max(4, x // 4)),
    }


def g7_direct_proportion(rng):
    k = rng.randint(2, 9)
    x1 = rng.randint(2, 10)
    y1 = k * x1
    x2 = rng.randint(2, 10)
    while x2 == x1:
        x2 = rng.randint(2, 10)
    y2 = k * x2
    return {
        "content": f"Đại lượng y tỉ lệ thuận với đại lượng x. Biết khi x = {x1} thì y = {y1}. Hỏi khi x = {x2} thì y bằng bao nhiêu?",
        "topic": "Đại lượng tỉ lệ thuận",
        "choices": numeric_choices(rng, y2, spread=max(5, y2 // 4)),
    }


def g7_inverse_proportion(rng):
    const = rng.choice([12, 18, 24, 36, 48, 60, 72, 84, 96])
    divisors = [d for d in range(2, 13) if const % d == 0]
    x1 = rng.choice(divisors)
    y1 = const // x1
    remaining = [d for d in divisors if d != x1] or [x1]
    x2 = rng.choice(remaining)
    y2 = const // x2
    return {
        "content": f"Đại lượng y tỉ lệ nghịch với đại lượng x. Biết khi x = {x1} thì y = {y1}. Hỏi khi x = {x2} thì y bằng bao nhiêu?",
        "topic": "Đại lượng tỉ lệ nghịch",
        "choices": numeric_choices(rng, y2, spread=max(4, y2 // 4)),
    }


def g7_triangle_angle_sum(rng):
    correct = rng.randint(20, 100)
    remaining = 180 - correct
    a = rng.randint(20, remaining - 20)
    b = remaining - a
    return {
        "content": f"Một tam giác có hai góc lần lượt là {a}° và {b}°. Tính số đo góc còn lại.",
        "topic": "Tổng ba góc của tam giác",
        "choices": numeric_choices(rng, correct, spread=10),
    }


def g7_absolute_value(rng):
    a = rng.randint(-30, 30)
    while a == 0:
        a = rng.randint(-30, 30)
    correct = abs(a)
    return {
        "content": f"Tính |{a}|.",
        "topic": "Giá trị tuyệt đối",
        "choices": numeric_choices(rng, correct, spread=6, allow_negative=True),
    }


def g7_monomial_multiply(rng):
    c1 = rng.randint(2, 9)
    c2 = rng.randint(2, 9)
    e1 = rng.randint(1, 4)
    e2 = rng.randint(1, 4)
    coeff = c1 * c2
    exp = e1 + e2
    correct = f"{coeff}x^{exp}"
    wrongs = [f"{coeff}x^{exp+1}", f"{c1+c2}x^{exp}", f"{coeff}x^{e1*e2}"]
    return {
        "content": f"{c1}x^{e1} × {c2}x^{e2} = ?",
        "topic": "Nhân đơn thức",
        "choices": text_choices(rng, correct, wrongs),
    }


GRADE7_FACTORIES = [
    g7_power_product, g7_power_division, g7_proportion_find_x,
    g7_direct_proportion, g7_inverse_proportion, g7_triangle_angle_sum,
    g7_absolute_value, g7_monomial_multiply,
]


# =====================================================================
# LOP 8
# =====================================================================
PYTHAGOREAN_TRIPLES = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


def g8_linear_equation(rng):
    a = rng.randint(2, 9)
    x0 = rng.randint(-15, 15)
    while x0 == 0:
        x0 = rng.randint(-15, 15)
    b = rng.randint(-20, 20)
    c = a * x0 + b
    return {
        "content": f"Giải phương trình: {a}x + ({b}) = {c}. Tìm x.",
        "topic": "Phương trình bậc nhất một biến",
        "choices": numeric_choices(rng, x0, spread=5, allow_negative=True),
    }


def g8_pythagoras_hypotenuse(rng):
    a, b, c = rng.choice(PYTHAGOREAN_TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    return {
        "content": f"Một tam giác vuông có hai cạnh góc vuông dài {a} cm và {b} cm. Tính độ dài cạnh huyền.",
        "topic": "Định lí Pythagore",
        "choices": numeric_choices(rng, c, spread=6),
    }


def g8_pythagoras_leg(rng):
    a, b, c = rng.choice(PYTHAGOREAN_TRIPLES)
    if rng.random() < 0.5:
        a, b = b, a
    return {
        "content": f"Một tam giác vuông có cạnh huyền dài {c} cm và một cạnh góc vuông dài {a} cm. Tính độ dài cạnh góc vuông còn lại.",
        "topic": "Định lí Pythagore",
        "choices": numeric_choices(rng, b, spread=5),
    }


def g8_factor_common(rng):
    common = rng.randint(2, 9)
    x_coef = rng.randint(1, 9)
    const = rng.randint(1, 12)
    while math.gcd(x_coef, const) != 1:
        const = rng.randint(1, 12)
    correct = f"{common}({x_coef}x + {const})" if x_coef != 1 else f"{common}(x + {const})"
    full_x_coef = common * x_coef
    full_const = common * const
    content = f"Phân tích đa thức sau thành nhân tử: {full_x_coef}x + {full_const}"
    wrongs = [f"{common}({x_coef}x - {const})", f"{full_x_coef}(x + {const})", f"{max(2, common-1)}({x_coef+1}x + {const})"]
    return {
        "content": content,
        "topic": "Phân tích đa thức thành nhân tử",
        "choices": text_choices(rng, correct, wrongs),
    }


def g8_expand_square(rng):
    a = rng.randint(1, 9)
    b = rng.randint(1, 9)
    correct = a * a + 2 * a * b + b * b
    return {
        "content": f"Tính giá trị của (a + b)² biết a = {a} và b = {b}.",
        "topic": "Hằng đẳng thức đáng nhớ",
        "choices": numeric_choices(rng, correct, spread=max(10, correct // 5)),
    }


def g8_parallelogram_area(rng):
    base = rng.randint(6, 30)
    height = rng.randint(3, 20)
    correct = base * height
    return {
        "content": f"Một hình bình hành có đáy {base} cm và chiều cao {height} cm. Tính diện tích hình bình hành đó.",
        "topic": "Diện tích hình bình hành",
        "choices": numeric_choices(rng, correct, spread=max(15, correct // 5)),
    }


def g8_inequality_solution(rng):
    a = rng.randint(2, 6)
    multiplier = rng.randint(1, 8)
    b = a * multiplier
    threshold = multiplier
    correct_val = threshold + rng.randint(1, 5)
    wrong_vals = [threshold, threshold - rng.randint(1, 4), threshold - rng.randint(5, 8)]
    options = [correct_val] + wrong_vals
    rng.shuffle(options)
    return {
        "content": f"Trong các số sau, số nào là nghiệm của bất phương trình {a}x > {b}?",
        "topic": "Bất phương trình bậc nhất một biến",
        "choices": [(vn_int(v), v == correct_val) for v in options],
    }


def g8_quadrilateral_property(rng):
    items = [
        ("Hình bình hành có hai đường chéo như thế nào?", "cắt nhau tại trung điểm của mỗi đường", [
            "bằng nhau và song song", "vuông góc với nhau", "luôn bằng nhau"]),
        ("Hình thoi có hai đường chéo như thế nào?", "vuông góc với nhau", [
            "song song với nhau", "bằng nhau", "không cắt nhau"]),
        ("Hình chữ nhật có hai đường chéo như thế nào?", "bằng nhau và cắt nhau tại trung điểm", [
            "vuông góc với nhau", "song song với nhau", "không bằng nhau"]),
    ]
    content, correct, wrongs = rng.choice(items)
    return {
        "content": content,
        "topic": "Tứ giác đặc biệt",
        "choices": text_choices(rng, correct, wrongs),
    }


GRADE8_FACTORIES = [
    g8_linear_equation, g8_pythagoras_hypotenuse, g8_pythagoras_leg,
    g8_factor_common, g8_expand_square, g8_parallelogram_area,
    g8_inequality_solution, g8_quadrilateral_property,
]


# =====================================================================
# LOP 9
# =====================================================================
def g9_quadratic_vieta(rng):
    r1 = rng.randint(-9, 9)
    r2 = rng.randint(-9, 9)
    while r2 == r1:
        r2 = rng.randint(-9, 9)
    b = -(r1 + r2)
    c = r1 * r2
    kind = rng.choice(["sum", "product", "larger"])
    b_str = f"+ {b}" if b >= 0 else f"- {abs(b)}"
    c_str = f"+ {c}" if c >= 0 else f"- {abs(c)}"
    eq = f"x² {b_str}x {c_str} = 0"
    if kind == "sum":
        correct = r1 + r2
        question = f"Phương trình {eq} có tổng hai nghiệm là bao nhiêu?"
    elif kind == "product":
        correct = r1 * r2
        question = f"Phương trình {eq} có tích hai nghiệm là bao nhiêu?"
    else:
        correct = max(r1, r2)
        question = f"Phương trình {eq} có nghiệm lớn hơn là bao nhiêu?"
    return {
        "content": question,
        "topic": "Phương trình bậc hai - Hệ thức Vi-ét",
        "choices": numeric_choices(rng, correct, spread=8, allow_negative=True),
    }


def g9_linear_system(rng):
    x0 = rng.randint(1, 15)
    y0 = rng.randint(1, 15)
    s = x0 + y0
    d = x0 - y0
    return {
        "content": f"Tìm x biết: x + y = {s} và x - y = {d}.",
        "topic": "Hệ phương trình bậc nhất hai ẩn",
        "choices": numeric_choices(rng, x0, spread=5, allow_negative=True),
    }


def g9_sqrt_value(rng):
    base = rng.randint(2, 20)
    n = base * base
    return {
        "content": f"Tính √{n}.",
        "topic": "Căn thức bậc hai",
        "choices": numeric_choices(rng, base, spread=4),
    }


def g9_linear_function_value(rng):
    a = rng.randint(-9, 9)
    while a == 0:
        a = rng.randint(-9, 9)
    b = rng.randint(-20, 20)
    x = rng.randint(-10, 10)
    correct = a * x + b
    return {
        "content": f"Cho hàm số y = {a}x + ({b}). Tính y khi x = {x}.",
        "topic": "Hàm số bậc nhất",
        "choices": numeric_choices(rng, correct, spread=10, allow_negative=True),
    }


def g9_right_triangle_special_angle(rng):
    half = rng.randint(2, 20)
    c = half * 2
    return {
        "content": f"Tam giác ABC vuông tại A, góc B = 30°, cạnh huyền BC = {c} cm. Tính độ dài cạnh AC (đối diện góc B).",
        "topic": "Hệ thức lượng trong tam giác vuông",
        "choices": numeric_choices(rng, half, spread=4),
    }


def g9_circle_property(rng):
    items = [
        ("Góc nội tiếp chắn nửa đường tròn có số đo bằng bao nhiêu độ?", "90°", ["180°", "60°", "45°"]),
        ("Hai góc nội tiếp cùng chắn một cung thì có số đo như thế nào với nhau?", "bằng nhau", ["bù nhau", "phụ nhau", "gấp đôi nhau"]),
        ("Đường kính của đường tròn có độ dài gấp mấy lần bán kính?", "2 lần", ["3 lần", "1,5 lần", "4 lần"]),
    ]
    content, correct, wrongs = rng.choice(items)
    return {
        "content": content,
        "topic": "Góc và đường tròn",
        "choices": text_choices(rng, correct, wrongs),
    }


def g9_word_problem_age(rng):
    diff = rng.randint(20, 30)
    child_age = rng.randint(5, 15)
    parent_age = child_age + diff
    return {
        "content": f"Bố hơn con {diff} tuổi. Hiện tại con {child_age} tuổi. Hỏi bố hiện bao nhiêu tuổi?",
        "topic": "Toán có lời văn (phương trình)",
        "choices": numeric_choices(rng, parent_age, spread=6),
    }


GRADE9_FACTORIES = [
    g9_quadratic_vieta, g9_linear_system, g9_sqrt_value,
    g9_linear_function_value, g9_right_triangle_special_angle,
    g9_circle_property, g9_word_problem_age,
]


# =====================================================================
# LOP 10
# =====================================================================
TRIG_SPECIAL_TABLE = {
    ("sin", 30): "1/2", ("sin", 45): "√2/2", ("sin", 60): "√3/2", ("sin", 90): "1", ("sin", 0): "0",
    ("cos", 30): "√3/2", ("cos", 45): "√2/2", ("cos", 60): "1/2", ("cos", 90): "0", ("cos", 0): "1",
    ("tan", 30): "√3/3", ("tan", 45): "1", ("tan", 60): "√3", ("tan", 0): "0",
}


def g10_trig_special_value(rng):
    keys = list(TRIG_SPECIAL_TABLE.keys())
    func, degree = rng.choice(keys)
    correct = TRIG_SPECIAL_TABLE[(func, degree)]
    all_values = list(set(TRIG_SPECIAL_TABLE.values()))
    wrongs = [v for v in all_values if v != correct]
    rng.shuffle(wrongs)
    return {
        "content": f"Giá trị của {func}({degree}°) là bao nhiêu?",
        "topic": "Giá trị lượng giác của góc đặc biệt",
        "choices": text_choices(rng, correct, wrongs[:3]),
    }


def g10_quadratic_vertex(rng):
    a = rng.choice([1, 2, 3])
    h = rng.randint(-8, 8)
    b = -2 * a * h
    k_const = rng.randint(-10, 10)
    return {
        "content": f"Cho hàm số y = {a}x² + ({b})x + {k_const}. Tìm hoành độ đỉnh của parabol.",
        "topic": "Hàm số bậc hai",
        "choices": numeric_choices(rng, h, spread=4, allow_negative=True),
    }


def g10_set_intersection(rng):
    pool = list(range(1, 12))
    rng.shuffle(pool)
    a_set = set(pool[:5])
    overlap = rng.sample(list(a_set), k=min(2, len(a_set)))
    remaining_pool = [x for x in pool if x not in a_set]
    b_set = set(overlap + remaining_pool[:3])
    op = rng.choice(["giao", "hợp"])
    if op == "giao":
        result = a_set & b_set
        symbol = "∩"
    else:
        result = a_set | b_set
        symbol = "∪"
    a_text = "{" + "; ".join(str(x) for x in sorted(a_set)) + "}"
    b_text = "{" + "; ".join(str(x) for x in sorted(b_set)) + "}"
    correct = "{" + "; ".join(str(x) for x in sorted(result)) + "}"
    wrong1 = "{" + "; ".join(str(x) for x in sorted(a_set - b_set)) + "}"
    wrong2 = "{" + "; ".join(str(x) for x in sorted(b_set - a_set)) + "}"
    wrong3 = "{" + "; ".join(str(x) for x in sorted(a_set ^ b_set)) + "}"
    return {
        "content": f"Cho A = {a_text} và B = {b_text}. Tìm A {symbol} B.",
        "topic": "Tập hợp",
        "choices": text_choices(rng, correct, [wrong1, wrong2, wrong3]),
    }


def g10_vector_components(rng):
    x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
    dx, dy = rng.randint(-9, 9), rng.randint(-9, 9)
    while dx == 0 and dy == 0:
        dx, dy = rng.randint(-9, 9), rng.randint(-9, 9)
    x2, y2 = x1 + dx, y1 + dy
    return {
        "content": f"Trong mặt phẳng Oxy, cho A({x1}; {y1}) và B({x2}; {y2}). Tìm vectơ AB.",
        "topic": "Vectơ trong mặt phẳng",
        "choices": text_choices(rng, f"({dx}; {dy})", [f"({dx+1}; {dy})", f"({dx}; {dy+1})", f"({-dx}; {-dy})"]),
    }


XY_PYTHAGOREAN = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25)]


def g10_distance_two_points(rng):
    dx, dy, dist = rng.choice(XY_PYTHAGOREAN)
    if rng.random() < 0.5:
        dx, dy = dy, dx
    x1, y1 = rng.randint(-5, 5), rng.randint(-5, 5)
    sx, sy = rng.choice([-1, 1]), rng.choice([-1, 1])
    x2, y2 = x1 + sx * dx, y1 + sy * dy
    return {
        "content": f"Trong mặt phẳng Oxy, tính khoảng cách giữa hai điểm A({x1}; {y1}) và B({x2}; {y2}).",
        "topic": "Khoảng cách giữa hai điểm",
        "choices": numeric_choices(rng, dist, spread=4),
    }


def g10_inequality_solution(rng):
    a = rng.randint(2, 7)
    multiplier = rng.randint(1, 10)
    b = a * multiplier
    threshold = multiplier
    direction = rng.choice([">", "<"])
    if direction == ">":
        correct_text = f"x > {threshold}"
        wrongs = [f"x < {threshold}", f"x > {threshold+1}", f"x = {threshold}"]
    else:
        correct_text = f"x < {threshold}"
        wrongs = [f"x > {threshold}", f"x < {threshold-1}", f"x = {threshold}"]
    return {
        "content": f"Giải bất phương trình {a}x {direction} {b} (với {a} > 0). Tập nghiệm là gì?",
        "topic": "Bất phương trình bậc nhất",
        "choices": text_choices(rng, correct_text, wrongs),
    }


def g10_word_problem_linear(rng):
    rate = rng.randint(2, 9) * 1000
    fixed = rng.randint(5, 20) * 1000
    hours = rng.randint(2, 8)
    correct = rate * hours + fixed
    return {
        "content": f"Một thợ sửa xe tính phí {vn_int(fixed)} đồng cố định cộng thêm {vn_int(rate)} đồng cho mỗi giờ làm việc. Tính số tiền phải trả cho {hours} giờ làm việc.",
        "topic": "Toán có lời văn (hàm số bậc nhất)",
        "choices": numeric_choices(rng, correct, spread=max(5000, correct // 10)),
    }


GRADE10_FACTORIES = [
    g10_trig_special_value, g10_quadratic_vertex, g10_set_intersection,
    g10_vector_components, g10_distance_two_points,
    g10_inequality_solution, g10_word_problem_linear,
]


# =====================================================================
# LOP 11
# =====================================================================
def g11_arithmetic_sequence(rng):
    u1 = rng.randint(-10, 10)
    d = rng.randint(-9, 9)
    while d == 0:
        d = rng.randint(-9, 9)
    n = rng.randint(5, 20)
    correct = u1 + (n - 1) * d
    return {
        "content": f"Cho cấp số cộng có số hạng đầu u1 = {u1} và công sai d = {d}. Tính u{n}.",
        "topic": "Cấp số cộng",
        "choices": numeric_choices(rng, correct, spread=max(10, abs(correct) // 4 + 5), allow_negative=True),
    }


def g11_geometric_sequence(rng):
    u1 = rng.randint(1, 5)
    q = rng.randint(2, 3)
    n = rng.randint(2, 5)
    correct = u1 * (q ** (n - 1))
    return {
        "content": f"Cho cấp số nhân có số hạng đầu u1 = {u1} và công bội q = {q}. Tính u{n}.",
        "topic": "Cấp số nhân",
        "choices": numeric_choices(rng, correct, spread=max(10, correct // 3)),
    }


def g11_combination(rng):
    n = rng.randint(4, 9)
    k = rng.randint(2, n - 1)
    correct = math.comb(n, k)
    return {
        "content": f"Tính số tổ hợp chập {k} của {n} phần tử: C({n}, {k}) = ?",
        "topic": "Tổ hợp",
        "choices": numeric_choices(rng, correct, spread=max(8, correct // 3)),
    }


def g11_permutation(rng):
    n = rng.randint(3, 6)
    correct = math.factorial(n)
    return {
        "content": f"Có bao nhiêu cách sắp xếp {n} phần tử khác nhau theo một thứ tự (hoán vị)?",
        "topic": "Hoán vị",
        "choices": numeric_choices(rng, correct, spread=max(10, correct // 3)),
    }


def g11_probability_basic(rng):
    total = rng.choice([6, 10, 12, 20])
    favorable = rng.randint(1, total - 1)
    correct = f"{favorable}/{total}"
    return {
        "content": f"Một hộp có {total} tấm thẻ đánh số từ 1 đến {total}. Rút ngẫu nhiên 1 thẻ. Tính xác suất rút được thẻ ghi số không vượt quá {favorable}.",
        "topic": "Xác suất cổ điển",
        "choices": text_choices(rng, correct, [f"{favorable+1}/{total}", f"{favorable}/{total+1}", f"{total-favorable}/{total}"]),
    }


def g11_conjugate_angle(rng):
    items = [
        ("sin(180° - x) bằng gì?", "sin x", ["-sin x", "cos x", "-cos x"]),
        ("cos(180° - x) bằng gì?", "-cos x", ["cos x", "sin x", "-sin x"]),
        ("sin(90° - x) bằng gì?", "cos x", ["sin x", "-cos x", "-sin x"]),
        ("cos(-x) bằng gì?", "cos x", ["-cos x", "sin x", "-sin x"]),
        ("sin(-x) bằng gì?", "-sin x", ["sin x", "cos x", "-cos x"]),
    ]
    content, correct, wrongs = rng.choice(items)
    return {
        "content": content,
        "topic": "Công thức góc liên kết",
        "choices": text_choices(rng, correct, wrongs),
    }


def g11_derivative_polynomial(rng):
    a = rng.randint(2, 9)
    b = rng.randint(-9, 9)
    c = rng.randint(-9, 9)
    b_str = f"+ {b}" if b >= 0 else f"- {abs(b)}"
    c_str = f"+ {c}" if c >= 0 else f"- {abs(c)}"
    correct = f"{2*a}x {b_str}"
    content = f"Tính đạo hàm của hàm số y = {a}x² {b_str}x {c_str}."
    wrongs = [f"{a}x {b_str}", f"{2*a}x {c_str}", f"{2*a}x"]
    return {
        "content": content,
        "topic": "Đạo hàm",
        "choices": text_choices(rng, correct, wrongs),
    }


GRADE11_FACTORIES = [
    g11_arithmetic_sequence, g11_geometric_sequence, g11_combination,
    g11_permutation, g11_probability_basic, g11_conjugate_angle,
    g11_derivative_polynomial,
]


# =====================================================================
# LOP 12
# =====================================================================
def g12_logarithm_basic(rng):
    a = rng.choice([2, 3, 5])
    k = rng.randint(2, 6)
    value = a ** k
    return {
        "content": f"Tính log_{a}({value}).",
        "topic": "Logarit",
        "choices": numeric_choices(rng, k, spread=3),
    }


def g12_exponential_equation(rng):
    a = rng.choice([2, 3, 5])
    k = rng.randint(1, 6)
    value = a ** k
    return {
        "content": f"Giải phương trình {a}^x = {value}. Tìm x.",
        "topic": "Phương trình mũ",
        "choices": numeric_choices(rng, k, spread=3),
    }


def g12_derivative_at_point(rng):
    a = rng.randint(1, 5)
    b = rng.randint(-9, 9)
    c = rng.randint(-9, 9)
    x0 = rng.randint(-5, 5)
    correct = 2 * a * x0 + b
    b_str = f"+ {b}" if b >= 0 else f"- {abs(b)}"
    c_str = f"+ {c}" if c >= 0 else f"- {abs(c)}"
    return {
        "content": f"Cho hàm số y = {a}x² {b_str}x {c_str}. Tính giá trị đạo hàm y' tại x = {x0}.",
        "topic": "Đạo hàm - ứng dụng",
        "choices": numeric_choices(rng, correct, spread=8, allow_negative=True),
    }


def g12_definite_integral_linear(rng):
    b = rng.randint(2, 9)
    a_upper = rng.randint(2, 8)
    while (b * a_upper * a_upper) % 2 != 0:
        a_upper = rng.randint(2, 8)
    correct = b * a_upper * a_upper // 2
    return {
        "content": f"Tính ∫ (từ 0 đến {a_upper}) của {b}x dx.",
        "topic": "Tích phân",
        "choices": numeric_choices(rng, correct, spread=max(10, correct // 4)),
    }


def g12_complex_add(rng):
    a, b = rng.randint(-9, 9), rng.randint(-9, 9)
    c, d = rng.randint(-9, 9), rng.randint(-9, 9)
    real = a + c
    imag = b + d

    def fmt(re, im):
        if im >= 0:
            return f"{re} + {im}i"
        return f"{re} - {abs(im)}i"

    correct = fmt(real, imag)
    wrongs = [fmt(real + 1, imag), fmt(real, imag + 1), fmt(a - c, b - d)]
    return {
        "content": f"Tính ({a} + {b}i) + ({c} + {d}i).",
        "topic": "Số phức",
        "choices": text_choices(rng, correct, wrongs),
    }


def g12_box_volume_lop12(rng):
    l = rng.randint(3, 12)
    w = rng.randint(2, 10)
    h = rng.randint(2, 10)
    correct = l * w * h
    return {
        "content": f"Một khối lăng trụ đứng có đáy là hình chữ nhật kích thước {l} cm × {w} cm, chiều cao {h} cm. Tính thể tích khối lăng trụ đó.",
        "topic": "Thể tích khối đa diện",
        "choices": numeric_choices(rng, correct, spread=max(20, correct // 5)),
    }


OXYZ_TRIPLES = [(1, 2, 2, 3), (2, 3, 6, 7), (2, 6, 9, 11), (1, 4, 8, 9), (3, 4, 12, 13), (4, 6, 12, 14), (6, 6, 7, 11), (4, 4, 7, 9), (2, 10, 11, 15)]


def g12_oxyz_distance(rng):
    dx, dy, dz, dist = rng.choice(OXYZ_TRIPLES)
    coords = [dx, dy, dz]
    rng.shuffle(coords)
    dx, dy, dz = coords
    x1, y1, z1 = rng.randint(-4, 4), rng.randint(-4, 4), rng.randint(-4, 4)
    sx, sy, sz = rng.choice([-1, 1]), rng.choice([-1, 1]), rng.choice([-1, 1])
    x2, y2, z2 = x1 + sx * dx, y1 + sy * dy, z1 + sz * dz
    return {
        "content": f"Trong không gian Oxyz, tính khoảng cách giữa hai điểm A({x1}; {y1}; {z1}) và B({x2}; {y2}; {z2}).",
        "topic": "Phương pháp toạ độ trong không gian",
        "choices": numeric_choices(rng, dist, spread=4),
    }


GRADE12_FACTORIES = [
    g12_logarithm_basic, g12_exponential_equation, g12_derivative_at_point,
    g12_definite_integral_linear, g12_complex_add, g12_box_volume_lop12,
    g12_oxyz_distance,
]


FACTORIES_BY_GRADE = {
    1: GRADE1_FACTORIES,
    2: GRADE2_FACTORIES,
    3: GRADE3_FACTORIES,
    4: GRADE4_FACTORIES,
    5: GRADE5_FACTORIES,
    6: GRADE6_FACTORIES,
    7: GRADE7_FACTORIES,
    8: GRADE8_FACTORIES,
    9: GRADE9_FACTORIES,
    10: GRADE10_FACTORIES,
    11: GRADE11_FACTORIES,
    12: GRADE12_FACTORIES,
}



def build_exam_questions(grade, seed, count):
    """Sinh danh sach cau hoi cho mot de thi, tron deu cac dang kien thuc."""
    rng = random.Random(seed)
    factories = FACTORIES_BY_GRADE[grade]
    questions = []
    seen_content = set()
    idx = 0
    attempts = 0
    while len(questions) < count and attempts < count * 30:
        attempts += 1
        factory = factories[idx % len(factories)]
        idx += 1
        q = factory(rng)
        if q["content"] in seen_content:
            continue
        seen_content.add(q["content"])
        questions.append(q)
    return questions
