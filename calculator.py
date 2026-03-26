def profit_calculator():
    birds = int(input("Number of birds: "))
    feed_cost = float(input("Feed cost per bird: "))
    selling_price = float(input("Selling price per bird: "))

    total_cost = birds * feed_cost
    revenue = birds * selling_price
    profit = revenue - total_cost

    print("Estimated Profit:", profit)