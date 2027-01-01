from sensorbudget import demo, run

data = demo()
data["budget"] = 1
result = run(data)
print(result[0])
