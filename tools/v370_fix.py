import pathlib
p=pathlib.Path("src/arica/app.py"); s=p.read_text(encoding="utf-8")
bad='''                _zone = getattr(self.interior, "escalator_zone", None)
            if _zone is not None:
                _x0, _z0, _x1, _z1, _dir = _zone
                if _x0 <= p.pos[0] <= _x1 and min(_z0, _z1) <= p.pos[2] <= max(_z0, _z1):
                    p.pos[2] += _dir * 6.0 * dt
                    if _dir > 0 and p.pos[2] >= max(_z0, _z1):
                        if getattr(self.interior, "kind", "") == "station":
                            if self.ticket and self.ticket_line == self.current_line:
                                self._enter_platform()
                            else:
                                p.pos[2] = min(_z0, _z1)
                                self.toast = "需要本站车票 · 请先在售票机买票"
                                self.toast_timer = 2.2
                        else:
                            self._exit_room()
                    elif _dir < 0 and p.pos[2] <= min(_z0, _z1):
                        self._exit_room()
            if getattr(self.interior, "kind", "") == "platform":
                    hint = "等列车进站 → 车门开启时按 E 上车"'''
s=s.replace(bad,'''                if getattr(self.interior, "kind", "") == "platform":
                    hint = "等列车进站 → 车门开启时按 E 上车"''')
# add zone logic in update_play interior branch
s=s.replace('''        else:
            if getattr(self.interior, "kind", "") == "platform":
                self._refresh_platform_train()
            self.tpcam.update(p, colliders, min(dt, 0.05))''','''        else:
            _zone = getattr(self.interior, "escalator_zone", None)
            if _zone is not None:
                _x0, _z0, _x1, _z1, _dir = _zone
                if _x0 <= p.pos[0] <= _x1 and min(_z0, _z1) <= p.pos[2] <= max(_z0, _z1):
                    p.pos[2] += _dir * 6.0 * dt
                    if _dir > 0 and p.pos[2] >= max(_z0, _z1):
                        if getattr(self.interior, "kind", "") == "station":
                            if self.ticket and self.ticket_line == self.current_line:
                                self._enter_platform()
                            else:
                                p.pos[2] = min(_z0, _z1)
                                self.toast = "需要本站车票 · 请先在售票机买票"
                                self.toast_timer = 2.2
                        else:
                            self._exit_room()
                    elif _dir < 0 and p.pos[2] <= min(_z0, _z1):
                        self._exit_room()
            if getattr(self.interior, "kind", "") == "platform":
                self._refresh_platform_train()
            self.tpcam.update(p, colliders, min(dt, 0.05))''')
p.write_text(s,encoding="utf-8")
print("fixed")
