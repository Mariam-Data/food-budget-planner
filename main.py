import pandas as pd

df = pd.read_csv("food_prices.csv")
price = dict(zip(df["product"], df["price"]))

# الكمية اللي فرد واحد بيحتاجها في الأسبوع
weekly_need = {
    "rice": 0.5,
    "lentils": 0.25,
    "pasta": 0.25,
    "oil": 0.15,
    "eggs": 4,
    "chicken": 0.5,
    "milk": 1,
    "tomatoes": 0.5,
    "potatoes": 0.5,
    "onions": 0.25,
    "bread": 14,
}

# بدائل أرخص: المنتج الغالي -> بديله
substitutes = {
    "chicken": "lentils",
    "rice": "pasta",
}


def basket_cost(basket, people):
    return sum(price[p] * q * people for p, q in basket.items())


budget = float(input("Weekly budget (EGP): "))
people = int(input("Number of people: "))

basket = dict(weekly_need)
total = basket_cost(basket, people)
print("Original total:", round(total, 1))

for expensive, cheaper in substitutes.items():
    if total <= budget:
        break
    if expensive in basket:
        qty = basket.pop(expensive)
        basket[cheaper] = basket.get(cheaper, 0) + qty
        print("Swapped", expensive, "->", cheaper)
        total = basket_cost(basket, people)

print("\nFinal basket:")
for product, qty in basket.items():
    print(" ", product, round(qty * people, 2))

print("Final total:", round(total, 1))
if total <= budget:
    print("Within budget")
else:
    print("Still over budget by", round(total - budget, 1))