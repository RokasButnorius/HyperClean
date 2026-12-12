"""Quick self-test for destructive helpers. Run: python tools/selftest.py"""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import apps, junk  # noqa: E402

failures = []


def check(label, condition, detail=""):
    print(("ok   " if condition else "FAIL ") + label + (f"  {detail}" if detail else ""))
    if not condition:
        failures.append(label)


# ---- safe recursive deletion
root = tempfile.mkdtemp(prefix="hc-test-")
os.makedirs(os.path.join(root, "nested", "deeper"))
with open(os.path.join(root, "a.bin"), "wb") as fh:
    fh.write(b"x" * 5000)
with open(os.path.join(root, "nested", "deeper", "b.tmp"), "wb") as fh:
    fh.write(b"y" * 3000)
stats = {"freed": 0, "skipped": 0}
junk._clear_dir(root, time.time() + 60, stats)
check("delete tree contents", stats["freed"] == 8000 and os.path.isdir(root), str(stats))
check("keeps root dir", os.listdir(root) == [], str(os.listdir(root)))
os.rmdir(root)

# ---- uninstall command building
msi = apps.build_command(
    {"uninstall": "MsiExec.exe /I{12345678-1234-1234-1234-123456789012}", "quiet_uninstall": ""},
    True,
)
check("msi silent", msi == ["MsiExec.exe", "/X{12345678-1234-1234-1234-123456789012}", "/passive", "/norestart"], str(msi))

nsis = apps.build_command(
    {"uninstall": '"C:\\Program Files\\App\\uninstall.exe" /foo', "quiet_uninstall": ""}, True
)
check("nsis silent", nsis[-1] == "/S", str(nsis))

inno = apps.build_command({"uninstall": '"C:\\App\\unins000.exe"', "quiet_uninstall": ""}, True)
check("inno silent", "/VERYSILENT" in inno, str(inno))

interactive = apps.build_command({"uninstall": '"C:\\App\\unins000.exe"', "quiet_uninstall": ""}, False)
check("interactive untouched", interactive == ['C:\\App\\unins000.exe'], str(interactive))

check("quiet_capable msi", apps.quiet_capable("MsiExec.exe /X{12345678-1234-1234-1234-123456789012}"))
check("quiet_capable nsis", apps.quiet_capable("C:\\x\\uninstall.exe"))
check("ps custom not quiet", not apps.quiet_capable("C:\\Foo\\setup.exe -remove"))

# ---- junk category pipeline (fake category pointing at a temp dir)
fake = tempfile.mkdtemp(prefix="hc-junk-")
for i, size in enumerate((4096, 2048, 1024)):
    path = os.path.join(fake, f"f{i}.tmp")
    with open(path, "wb") as fh:
        fh.write(b"z" * size)
    os.utime(path, (time.time() - 600, time.time() - 600))
junk.CATEGORIES.append(
    {
        "id": "zz_test",
        "title": "Test category",
        "desc": "internal",
        "safety": "safe",
        "admin": False,
        "icon": "broom",
        "kind": "files",
        "resolve": lambda: [fake],
    }
)
junk.CATEGORY_MAP["zz_test"] = junk.CATEGORIES[-1]
res = junk.clean(["zz_test"])
check("junk clean frees bytes", res["freed"] == 7168, str(res))
check("junk clean empties dir", os.listdir(fake) == [], str(os.listdir(fake)))
os.rmdir(fake)

print()
print("FAILURES:", failures if failures else "none")

# Let the background scan triggered by clean() finish before shutdown.
for _ in range(60):
    if not junk.status()["running"]:
        break
    time.sleep(0.5)

sys.exit(1 if failures else 0)
