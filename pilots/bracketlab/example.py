from bracketlab import demo, run

data = demo()
data["strengths"] = [-1.0, -0.5, 0.5, 1.0]
data["budget"] = 6
data["trials"] = 100
result = run(data)
print({k: round(v["close_fraction"], 3) for k, v in result.items()})
