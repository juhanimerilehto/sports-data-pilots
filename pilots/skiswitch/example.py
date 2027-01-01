from skiswitch import demo, run

data = demo()
cycle = {k: v[::2] for k, v in data["query"][0].items() if k != "Label"}
data["query"] = [cycle]
result = run(data)
print(result[0])
