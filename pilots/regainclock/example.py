from regainclock import demo, run

data = demo()
data["query"] = [[62, 35, 900]]
result = run(data)
print(round(result[0], 3))
