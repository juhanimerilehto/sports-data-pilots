from bikebalance import demo, run

data = demo()
data["history"] = {
    "library": [6, 8, 7, 5, 6, -2, -3] * 6,
    "park": [-6, -8, -7, -5, -6, 2, 3] * 6,
}
result = run(data)
print([(row["station"], round(row["net"], 1)) for row in result])
