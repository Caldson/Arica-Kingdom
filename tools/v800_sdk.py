import pathlib, json
# SDK: XOS cloud file helpers
p=pathlib.Path("src/arica/vtx_sdk.py"); s=p.read_text(encoding="utf-8")
if "def xos_files" not in s:
    s=s.replace('''    def pay(self''','''    def xos_files(self):
        return self._request("/api/xos/files", "GET")

    def xos_file(self, file_id):
        return self._request("/api/xos/files/" + str(file_id), "GET")

    def xos_save_file(self, path, content, mime="application/json"):
        return self._request("/api/xos/files", "POST",
                             {"path": path, "content": content, "type": mime})

    def pay(self''')
p.write_text(s,encoding="utf-8")
print("sdk cloud helpers")
