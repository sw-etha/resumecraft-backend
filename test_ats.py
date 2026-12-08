"""Test the ATS checker. Run this in a SECOND IDLE window (press F5)
while app.py is running in the first window."""
import json
import urllib.request

jd = ("We need a data analyst with Python, SQL, Tableau and Power BI skills. "
      "Python and SQL are required. Machine learning is a plus.")
resume = "Junior analyst skilled in Python, SQL and Excel."

data = json.dumps({"jd": jd, "resume": resume}).encode()
request = urllib.request.Request(
    "http://127.0.0.1:5000/ats", data, {"Content-Type": "application/json"}
)
result = json.loads(urllib.request.urlopen(request).read().decode())

print("Score:  ", result["score"], "%")
print("Matched:", ", ".join(result["matched"]))
print("Missing:", ", ".join(result["missing"]))
