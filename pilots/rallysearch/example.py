from rallysearch import demo, run

data = demo()
data["rallies"]["practice"] = ["serve", "drop", "net"]
data["query"] = ["serve", "drop", "net"]
data["k"] = 1
result = run(data)
print(result[0])
