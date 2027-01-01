from holdtrace import demo, run

data = demo()
data["sequence"] = [1, 2, None, 7]
result = run(data)
print(result[0])
