import unreal
w = unreal.EditorLevelLibrary.get_editor_world()
print("WORLD_ATTRS:", sorted(a for a in dir(w) if "subsystem" in a.lower() or "Subsystem" in a))
try:
    print("HAS CommanderLevelFixSubsystem:", hasattr(unreal, "CommanderLevelFixSubsystem"))
    print("CLASS:", unreal.CommanderLevelFixSubsystem)
except Exception as e:
    print("CLASS_LOOKUP_FAILED:", repr(e))
print("PROBE_DONE")
