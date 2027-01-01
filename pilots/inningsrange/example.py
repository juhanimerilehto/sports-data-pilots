from inningsrange import demo, run

data = demo()
data["query"] = [[10, 82, 2]]
result = run(data)
print(result[0])
