import uiautomator2 as u2

d = u2.connect()  # connect to device
xml = d.dump_hierarchy(compressed=True)
with open("view.xml", "w", encoding="utf-8") as f:
    f.write(xml)

print("Dump saved to view.xml")
