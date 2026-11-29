import pathlib
# game fallback: recover entitlements from polluted xos devices too
p = pathlib.Path("src/arica/app.py")
s = p.read_text(encoding="utf-8")
s = s.replace('''                for entry in (acc.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        ids.append(str(iid))''','''                for entry in (acc.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        ids.append(str(iid))
                for dev in (acc.get("xosDevices") or []) + ([acc.get("xos")] if acc.get("xos") else []):
                    if isinstance(dev, dict):
                        pid = str(dev.get("productId") or "")
                        if pid.startswith("arica-kingdom"):
                            ids.append(pid)''')
s = s.replace('''                for entry in ((me.get("account") or {}).get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        library.append(str(iid))''','''                acc0 = me.get("account") or {}
                for entry in (acc0.get("library") or []):
                    iid = entry.get("id") if isinstance(entry, dict) else entry
                    if iid:
                        library.append(str(iid))
                for dev in (acc0.get("xosDevices") or []) + ([acc0.get("xos")] if acc0.get("xos") else []):
                    if isinstance(dev, dict):
                        pid = str(dev.get("productId") or "")
                        if pid.startswith("arica-kingdom"):
                            library.append(pid)''')
p.write_text(s, encoding="utf-8")

# store pages: hide game items from XOS device lists
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\xos.html")
s = p.read_text(encoding="utf-8")
s = s.replace("""                return raw.filter((item) => item && typeof item === "object").map((item, index) => ({""",
"""                return raw.filter((item) => item && typeof item === "object"
                    && !String(item.productId || "").startsWith("arica-kingdom")).map((item, index) => ({""")
p.write_text(s, encoding="utf-8")

p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\shop.html")
s = p.read_text(encoding="utf-8")
s = s.replace("""            if (Array.isArray(account.xosDevices)) {
                return account.xosDevices.filter((item) => item && typeof item === "object");
            }
            return account.xos && typeof account.xos === "object" ? [account.xos] : [];""",
"""            const clean = (item) => item && typeof item === "object"
                && !String(item.productId || "").startsWith("arica-kingdom");
            if (Array.isArray(account.xosDevices)) {
                return account.xosDevices.filter(clean);
            }
            return account.xos && clean(account.xos) ? [account.xos] : [];""")
p.write_text(s, encoding="utf-8")

# worker: non-XOS bundles must not create XOS licenses; record library instead
p = pathlib.Path(r"C:\Users\minec\Desktop\项目\GitHub\Vitual XRing\worker\index.js")
s = p.read_text(encoding="utf-8", errors="replace")
s = s.replace("""        if (product.bundle) {
            const devices = xosDevicesOf(account);
            for (const bundled of bundleProducts) {
                devices.push(xosLicenseFromProduct(bundled, time));
            }
            if (devices.length) {
                account.xosDevices = devices;
                account.xos = devices[devices.length - 1];
                account.xosDeviceId = account.xos.id;
            }
        } else if (product.type === "xosapp") {""",
"""        if (product.bundle) {
            const isXosBundle = bundleProducts.every((item) => item
                && (item.xosFormFactor || item.xosEdition || String(item.type || "").startsWith("xos")));
            if (isXosBundle) {
                const devices = xosDevicesOf(account);
                for (const bundled of bundleProducts) {
                    devices.push(xosLicenseFromProduct(bundled, time));
                }
                if (devices.length) {
                    account.xosDevices = devices;
                    account.xos = devices[devices.length - 1];
                    account.xosDeviceId = account.xos.id;
                }
            } else {
                const library = Array.isArray(account.library) ? account.library : [];
                for (const bundled of bundleProducts) {
                    if (!library.some((entry) => entry && entry.id === bundled.id)) {
                        library.push({ id: bundled.id, name: bundled.name, at: time, price: bundled.price });
                    }
                }
                account.library = library;
            }
        } else if (product.type === "xosapp") {""")
p.write_text(s, encoding="utf-8")
print("patched xos pollution")
