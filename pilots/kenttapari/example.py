from kenttapari import demo, run

data = demo()
data["radius"] = 5
result = run(data)
print([row["pair"] for row in result])
