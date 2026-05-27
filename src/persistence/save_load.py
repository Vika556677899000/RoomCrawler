import json
from pathlib import Path


class SaveData:
    def __init__(self, meta_coins: int = 0, unlocks: dict[str, int] | None = None,
                 best_wave: int = 0):
        self.meta_coins = meta_coins
        self.unlocks: dict[str, int] = dict(unlocks) if unlocks else {}
        self.best_wave = best_wave

    def level(self, key: str) -> int:
        return int(self.unlocks.get(key, 0))

    def upgrade(self, key: str) -> None:
        self.unlocks[key] = self.level(key) + 1

    def to_dict(self) -> dict:
        return {
            "meta_coins": int(self.meta_coins),
            "unlocks": {str(k): int(v) for k, v in self.unlocks.items()},
            "best_wave": int(self.best_wave),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SaveData":
        raw = data.get("unlocks", {})
        if isinstance(raw, list):
            unlocks = {str(k): 1 for k in raw}
        elif isinstance(raw, dict):
            unlocks = {str(k): int(v) for k, v in raw.items()}
        else:
            unlocks = {}
        return cls(
            meta_coins=int(data.get("meta_coins", 0)),
            unlocks=unlocks,
            best_wave=int(data.get("best_wave", 0)),
        )


class SaveLoad:
    def __init__(self, path: str | Path):
        self._path = Path(path)

    def save(self, data: SaveData) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as f:
            json.dump(data.to_dict(), f, ensure_ascii=False, indent=2)

    def load(self) -> SaveData:
        if not self._path.exists():
            return SaveData()
        try:
            with self._path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return SaveData.from_dict(data)
        except (json.JSONDecodeError, OSError):
            return SaveData()

    def exists(self) -> bool:
        return self._path.exists()
