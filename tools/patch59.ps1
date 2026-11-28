import pathlib
p = pathlib.Path("src/arica/gfx.py")
s = p.read_text(encoding="utf-8")
s = s.replace('emissive_col += shoplight * band * (0.35 + 0.9 * u_night) * 2.2;',
              'emissive_col += shoplight * band * (0.30 + 0.55 * u_night) * (1.1 + 0.35 * hash21(cell * 5.0));')
s = s.replace('''            if (is_lit > 0.5) {
                emissive_col += warm * 2.4;
                emissive += 1.0;
            }''','''            if (is_lit > 0.5) {
                emissive_col += warm * (0.75 + 0.55 * hash21(cell * 9.1 + seed));
                emissive += 1.0;
            }''')
s = s.replace('''        float s = hash(floor(sp));
        float tw = 0.7 + 0.3 * sin(u_time * 2.0 + s * 40.0);
        col += vec3(step(0.994, s) * tw) * u_night * 1.4;''','''        float s = hash(floor(sp));
        float tw = 0.7 + 0.3 * sin(u_time * 2.0 + s * 40.0);
        col += vec3(step(0.997, s) * tw) * u_night * 1.1;''')
p.write_text(s, encoding="utf-8")

p = pathlib.Path("src/arica/systems.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''    night_zenith = np.array([0.006, 0.010, 0.030], F32)
    night_horizon = np.array([0.030, 0.042, 0.075], F32)''','''    night_zenith = np.array([0.010, 0.016, 0.042], F32)
    night_horizon = np.array([0.045, 0.058, 0.095], F32)''')
s = s.replace('''    sun_color = sun_color * sun_strength''','''    sun_color = sun_color * sun_strength
    moon = np.array([0.55, 0.66, 1.0], F32)
    sun_color = sun_color * (1.0 - night * 0.45) + moon * (0.16 * night)''')
s = s.replace('''    sky_amb = np.array([0.030, 0.040, 0.070], F32) + (np.array([0.36, 0.45, 0.60], F32) -
                                                      np.array([0.030, 0.040, 0.070], F32)) * day
    ground_amb = np.array([0.012, 0.013, 0.016], F32) + (np.array([0.15, 0.14, 0.13], F32) -
                                                         np.array([0.012, 0.013, 0.016], F32)) * day''','''    sky_amb = np.array([0.095, 0.115, 0.165], F32) + (np.array([0.36, 0.45, 0.60], F32) -
                                                      np.array([0.095, 0.115, 0.165], F32)) * day
    ground_amb = np.array([0.045, 0.048, 0.060], F32) + (np.array([0.15, 0.14, 0.13], F32) -
                                                         np.array([0.045, 0.048, 0.060], F32)) * day''')
p.write_text(s, encoding="utf-8")
print("ok")
