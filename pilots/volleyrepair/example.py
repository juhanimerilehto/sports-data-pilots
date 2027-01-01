from volleyrepair import demo, run

data = demo()
data["query"] = ["serve", "?", "set", "attack"]
result = run(data)
print(result[0])
