from cyclegap import demo, run

data = demo()
data["query"] = [[8, 0, 27, 21], [9, 0, None, None]]
result = run(data)
print([(row["estimate"], row["reason"]) for row in result])
