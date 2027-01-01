from turnorrest import demo, run

data = demo()
data["signal"] = data["signal"][:300]  # First ten seconds at 30 Hz
result = run(data)
print(result["turn_seconds"])
