from stridecheck import demo, run

data = demo()
data["query"] = [[0.52, 0.27]]
result = run(data)
print(result[0])
