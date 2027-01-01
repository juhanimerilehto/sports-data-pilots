from servemap import demo, run

data = demo()
data["query"] = [["A", "deuce", "30-30"]]
result = run(data)
print(result[0]["directions_456"])
