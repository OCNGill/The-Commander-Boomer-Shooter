import unreal

names = [n for n in dir(unreal) if "eference" in n or "efOptions" in n]
print("REFNAMES: %s" % names)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for n in names:
    obj = getattr(unreal, n)
    if isinstance(obj, type):
        try:
            members = [m for m in dir(obj) if not m.startswith("_")]
            print("CLASS %s members: %s" % (n, members[:20]))
        except Exception as e:
            unreal.log("CLASS %s probe fail: %s" % (n, e))
# try candidate call forms
candidates = []
for n in names:
    obj = getattr(unreal, n)
    if isinstance(obj, type):
        for m in dir(obj):
            if m.startswith("include_unreachable") or m == "default" or m == "none":
                candidates.append((n, m))
print("CANDIDATES: %s" % candidates)
for cls_name, member in candidates[:6]:
    try:
        val = getattr(getattr(unreal, cls_name), member)
        r = reg.get_referencers("/Game/Maps/M_Blockout01", val)
        print("WORKS: %s.%s -> %d referencers" % (cls_name, member, len(r)))
    except Exception as e:
        print("FAIL: %s.%s : %s" % (cls_name, member, e))
print("PROBE DONE")
