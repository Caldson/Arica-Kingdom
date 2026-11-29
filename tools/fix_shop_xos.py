import pathlib
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\shop.html")
s = p.read_text(encoding="utf-8")
if "function isXosItem(item)" not in s:
    s = s.replace('''        function isXosUpgrade(item) {''','''        function isXosItem(item) {
            return Boolean(item && (item.xosFormFactor || String(item.type || "").startsWith("xos")));
        }

        function isXosUpgrade(item) {''')
s = s.replace('''                } else if (item.virtual && !item.bundle && item.type !== "xosapp" && ownedXosDevices().length) {''','''                } else if (isXosItem(item) && item.virtual && !item.bundle && item.type !== "xosapp" && ownedXosDevices().length) {''')
s = s.replace('''                if (xosLink) {
                    xosLink.hidden = !item.virtual;
                    xosLink.textContent = item.type === "xosapp"
                        ? "打开 XOS 使用「共享文件」→"
                        : item.xosFormFactor === "phone" ? "打开 XOS 云手机 →" : "打开 XOS 云电脑 →";
                }''','''                if (xosLink) {
                    const xos = isXosItem(item);
                    xosLink.hidden = !xos;
                    if (xos) {
                        xosLink.textContent = item.type === "xosapp"
                            ? "打开 XOS 使用「共享文件」→"
                            : item.xosFormFactor === "phone" ? "打开 XOS 云手机 →" : "打开 XOS 云电脑 →";
                    } else {
                        xosLink.textContent = "";
                    }
                }''')
p.write_text(s, encoding="utf-8")
print("patched shop classification")
