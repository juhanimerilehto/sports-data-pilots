from setboundary import demo, run

data = demo()
data["signal"] = data["signal"][:1500]  # First 30 seconds at 50 Hz
data["gap"] = 1
result = run(data)
print(result)
