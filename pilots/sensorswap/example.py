from sensorswap import demo, run

data = demo()
wrist, chest, ankle = data["query"][0]
data["query"] = [[chest, ankle, wrist]]
result = run(data)
print(result[0])
