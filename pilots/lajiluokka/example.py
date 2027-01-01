from lajiluokka import demo, run

data = demo()
data["train"].extend([["Harjun kuntosali", "gym"], ["Kylän kuntosali", "gym"]])
data["query"] = ["Rannan kuntosali"]
result = run(data)
print(result[0]["candidates"])
