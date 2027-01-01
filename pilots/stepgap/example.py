from stepgap import demo, run

data = demo()
data["day"] = [20, None, 780, 370, 48]
result = run(data)
print(result["median_bins"])
