from src.memory.memory import Memory


memory = Memory()

memory.remember("favorite_browser", "microsoft")

print("Stored:")
print(memory.recall("favorite_browser"))

print("\nAll memories:")
print(memory.get_all())