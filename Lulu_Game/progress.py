from config import SAVE_FILE, json

class ProgressStore:
    @staticmethod
    def load_progress():
        data = {"unlocked": 1, "keys": [False, False, False]}
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            keys = [bool(k) for k in saved.get("keys", [])][:3]
            data["keys"] = keys + [False] * (3 - len(keys))
            data["unlocked"] = max(1, min(3, int(saved.get("unlocked", 1))))
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        return data


    @staticmethod
    def save_progress(p):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(p, f)
        except OSError:
            pass


