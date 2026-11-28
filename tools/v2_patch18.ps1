import pathlib
p = pathlib.Path("src/arica/actors.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''        while len(self.peds) < target:
            ang = random.uniform(0, math.tau)
            dist = random.uniform(8, min(radius, 90))
            x = player.pos[0] + math.cos(ang) * dist
            z = player.pos[2] + math.sin(ang) * dist
            self.peds.append(Pedestrian(x, z))''','''        tries = 0
        while len(self.peds) < target and tries < target * 6:
            tries += 1
            ang = random.uniform(0, math.tau)
            dist = random.uniform(8, min(radius, 90))
            x = player.pos[0] + math.cos(ang) * dist
            z = player.pos[2] + math.sin(ang) * dist
            if W.road_at(x / W.S, z / W.S, margin=45.0) is None:
                continue
            self.peds.append(Pedestrian(x, z))''')
p.write_text(s, encoding="utf-8")
print("ok")
