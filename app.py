import math
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="حاسبة ميزانية الأكل", page_icon="🛒")

st.markdown(
    """
    <style>
    [data-testid="stMarkdownContainer"] { direction: rtl; text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# 1) الداتا
# ---------------------------------------------------------------
@st.cache_data
def load_prices():
    path = Path(__file__).parent / "food_prices.csv"
    df = pd.read_csv(path)
    return dict(zip(df["product"], df["price"]))


price = load_prices()

# الاسم بالعربي، الوحدة، الكمية الأسبوعية للفرد، الأولوية الافتراضية (1 أساسي، 2 مهم، 3 ممكن أستغنى)
PRODUCTS = {
    "rice":     ("رز",      "كجم",   0.5,  1),
    "lentils":  ("عدس",     "كجم",   0.25, 1),
    "pasta":    ("مكرونة",  "كجم",   0.25, 2),
    "oil":      ("زيت",     "لتر",   0.15, 1),
    "eggs":     ("بيض",     "بيضة",  4,    2),
    "chicken":  ("فراخ",    "كجم",   0.5,  2),
    "milk":     ("لبن",     "لتر",   1,    3),
    "tomatoes": ("طماطم",   "كجم",   0.5,  2),
    "potatoes": ("بطاطس",   "كجم",   0.5,  2),
    "onions":   ("بصل",     "كجم",   0.25, 2),
    "bread":    ("عيش",     "رغيف",  14,   1),
}

# بدائل أرخص: المنتج الغالي -> بديله
SUBSTITUTES = {"chicken": "lentils", "rice": "pasta"}

PRIORITY_LABELS = ["أساسي", "مهم", "ممكن أستغنى"]
PRIORITY_VALUE = {"أساسي": 1, "مهم": 2, "ممكن أستغنى": 3}
COUNTABLE_UNITS = {"بيضة", "رغيف"}

missing = [k for k in PRODUCTS if k not in price]
if missing:
    st.warning("المنتجات دي مش موجودة في ملف الأسعار وهتتتجاهل: " + "، ".join(missing))
PRODUCTS = {k: v for k, v in PRODUCTS.items() if k in price}


def name_of(key):
    return PRODUCTS[key][0]


def unit_of(key):
    return PRODUCTS[key][1]


def fmt(x):
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.2f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------
# 2) المنطق
# ---------------------------------------------------------------
def total_cost(items):
    return sum(price[i["key"]] * i["qty"] for i in items)


def apply_substitutes(items, budget):
    """يبدّل الغالي بالأرخص طالما لسه فوق الميزانية."""
    swapped = []
    for expensive, cheaper in SUBSTITUTES.items():
        if total_cost(items) <= budget:
            break
        src = next((i for i in items if i["key"] == expensive), None)
        if src is None:
            continue
        items.remove(src)
        dst = next((i for i in items if i["key"] == cheaper), None)
        if dst is None:
            dst = {"key": cheaper, "qty": 0, "need": 0,
                   "priority": src["priority"], "swapped": True, "scaled": False}
            items.append(dst)
        dst["qty"] += src["qty"]
        dst["need"] += src["need"]
        dst["priority"] = min(dst["priority"], src["priority"])
        dst["swapped"] = True
        swapped.append(f"{name_of(expensive)} ← {name_of(cheaper)}")
    return swapped


def shrink_to_budget(items, budget):
    """يقلل الكميات حسب الأولوية: الأقل أهمية الأول."""
    floors = ((3, 0.0), (2, 0.5), (1, 0.6))  # أقل نسبة ممكن نقلل لها كل مستوى
    for level, floor in floors:
        excess = total_cost(items) - budget
        if excess <= 1e-9:
            break
        group = [i for i in items if i["priority"] == level]
        cost = sum(price[i["key"]] * i["qty"] for i in group)
        if cost <= 0:
            continue
        cut = min(excess, cost * (1 - floor))
        factor = (cost - cut) / cost
        for i in group:
            i["qty"] *= factor
            i["scaled"] = True

    # تقريب لأسفل عشان التكلفة ما تعديش الميزانية
    for i in items:
        if i["scaled"]:
            step = 1 if unit_of(i["key"]) in COUNTABLE_UNITS else 0.05
            i["qty"] = math.floor(i["qty"] / step + 1e-9) * step


# ---------------------------------------------------------------
# 3) الواجهة
# ---------------------------------------------------------------
st.title("حاسبة ميزانية الأكل الأسبوعية 🛒")

col1, col2 = st.columns(2)
budget = col1.number_input("الميزانية الأسبوعية (جنيه)", min_value=0.0, value=500.0, step=50.0)
people = col2.number_input("عدد الأفراد", min_value=1, value=4, step=1)

st.subheader("احتياجاتك")
st.caption("شيلي العلامة من أي صنف مش محتاجاه، وعدّلي الكمية والأولوية زي ما تحبي.")

needs_df = pd.DataFrame(
    {
        "اختار": [True] * len(PRODUCTS),
        "المنتج": [f"{name_of(k)} ({unit_of(k)})" for k in PRODUCTS],
        "الكمية للفرد في الأسبوع": [v[2] for v in PRODUCTS.values()],
        "الأولوية": [PRIORITY_LABELS[v[3] - 1] for v in PRODUCTS.values()],
    },
    index=list(PRODUCTS.keys()),
)

edited = st.data_editor(
    needs_df,
    hide_index=True,
    use_container_width=True,
    num_rows="fixed",
    disabled=["المنتج"],
    column_config={
        "اختار": st.column_config.CheckboxColumn("اختار"),
        "الكمية للفرد في الأسبوع": st.column_config.NumberColumn(
            "الكمية للفرد في الأسبوع", min_value=0.0, step=0.05
        ),
        "الأولوية": st.column_config.SelectboxColumn("الأولوية", options=PRIORITY_LABELS),
    },
    key="needs_editor",
)

use_subs = st.checkbox("استخدم البدائل الأرخص لو الميزانية مش كفاية (فراخ ← عدس، رز ← مكرونة)", value=True)

# بناء السلة من اختياراتك
items = []
for key, row in edited.iterrows():
    qty = float(row["الكمية للفرد في الأسبوع"]) * people
    if row["اختار"] and qty > 0:
        items.append(
            {
                "key": key,
                "qty": qty,
                "need": qty,
                "priority": PRIORITY_VALUE[row["الأولوية"]],
                "swapped": False,
                "scaled": False,
            }
        )

if not items:
    st.info("اختاري صنف واحد على الأقل.")
    st.stop()

original_total = total_cost(items)

swaps = []
if use_subs:
    swaps = apply_substitutes(items, budget)
shrink_to_budget(items, budget)
final_total = total_cost(items)

# ---------------------------------------------------------------
# 4) النتيجة
# ---------------------------------------------------------------
st.divider()
st.subheader("النتيجة")

coverage = min(100.0, budget / original_total * 100) if original_total > 0 else 100.0
m1, m2, m3 = st.columns(3)
m1.metric("تكلفة احتياجاتك الأصلية", f"{fmt(round(original_total, 1))} جنيه")
m2.metric("الميزانية", f"{fmt(budget)} جنيه")
m3.metric("الميزانية بتغطي", f"{round(coverage)}%")

if swaps:
    st.info("تم استبدال: " + "، ".join(swaps))

rows = []
full, partial, none = 0, 0, 0
for i in items:
    cost = price[i["key"]] * i["qty"]
    ratio = i["qty"] / i["need"] if i["need"] > 0 else 1
    if i["qty"] <= 1e-9:
        status = "مش هيتشرى"
        none += 1
    elif i["swapped"]:
        status = "بديل"
        full += 1
    elif ratio >= 0.999:
        status = "كامل"
        full += 1
    else:
        status = f"جزئي ({round(ratio * 100)}%)"
        partial += 1
    rows.append(
        {
            "المنتج": name_of(i["key"]),
            "الوحدة": unit_of(i["key"]),
            "المطلوب": fmt(i["need"]),
            "هتشتري": fmt(i["qty"]),
            "التكلفة (جنيه)": round(cost, 1),
            "الحالة": status,
        }
    )

result_df = pd.DataFrame(rows)
st.dataframe(result_df, hide_index=True, use_container_width=True)

st.write(f"✅ كامل أو بديل: {full} صنف  |  🔸 جزئي: {partial} صنف  |  ❌ مش هيتشرى: {none} صنف")

if final_total <= budget + 1e-9:
    st.success(f"الإجمالي {fmt(round(final_total, 1))} جنيه، في حدود الميزانية ✅ (فاضل {fmt(round(budget - final_total, 1))} جنيه)")
else:
    st.error(
        f"حتى بعد أقصى تقليل، الإجمالي {fmt(round(final_total, 1))} جنيه "
        f"وفوق الميزانية بـ {fmt(round(final_total - budget, 1))} جنيه"
    )

# رسم بياني: الفلوس رايحة فين
spend = result_df[result_df["التكلفة (جنيه)"] > 0].set_index("المنتج")["التكلفة (جنيه)"]
if not spend.empty:
    st.subheader("الفلوس رايحة فين؟")
    st.bar_chart(spend)
    share = (spend / spend.sum() * 100).round().astype(int)
    st.write("  |  ".join(f"{n}: {p}%" for n, p in share.sort_values(ascending=False).items()))

# تحميل قايمة الشراء
shopping = result_df[result_df["هتشتري"] != "0"][["المنتج", "هتشتري", "الوحدة", "التكلفة (جنيه)"]]
st.download_button(
    "⬇️ نزّلي قايمة الشراء",
    data=shopping.to_csv(index=False).encode("utf-8-sig"),
    file_name="shopping_list.csv",
    mime="text/csv",
)
