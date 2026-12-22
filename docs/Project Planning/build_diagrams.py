"""Build every diagram and merge them into ONE draw.io file with one tab per diagram.

Usage (from this folder):  python build_diagrams.py
Output: room-booking-diagrams.drawio
Tabs: User Flow · ER Diagram · System Architecture · Sequence – Login · Sequence – Create Booking
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "room-booking-diagrams.drawio")
GENERATORS = ["gen_userflow.py", "gen_erd.py", "gen_architecture.py", "gen_sequence.py"]

diagrams = []
with tempfile.TemporaryDirectory() as tmp:
    for g in GENERATORS:
        part = os.path.join(tmp, g.replace(".py", ".drawio"))
        subprocess.run([sys.executable, os.path.join(HERE, g), part], check=True, stdout=subprocess.DEVNULL)
        with open(part, encoding="utf-8") as f:
            diagrams += re.findall(r"<diagram\b.*?</diagram>", f.read(), flags=re.S)

ids = [re.search(r'<diagram id="([^"]+)"', d).group(1) for d in diagrams]
assert len(ids) == len(set(ids)), f"duplicate tab ids: {ids}"

with open(OUT, "w", encoding="utf-8") as f:
    f.write('<mxfile host="app.diagrams.net" type="device">' + "".join(diagrams) + "</mxfile>")
names = [re.search(r'name="([^"]+)"', d).group(1) for d in diagrams]
print(f"{OUT}\n" + "\n".join(f"  tab {i + 1}: {n}" for i, n in enumerate(names)))
