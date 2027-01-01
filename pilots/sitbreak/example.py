from sitbreak import demo, run

data = demo()
data["signal"] = data["signal"][:300]  # First six seconds at 50 Hz
result = run(data)
print(result)
