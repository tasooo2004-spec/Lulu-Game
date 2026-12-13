from abc import ABC, abstractmethod

class Level(ABC):
    @abstractmethod
    def update(self, dt):
        pass

    @abstractmethod
    def draw(self):
        pass

    @abstractmethod
    def on_key(self, key):
        pass

    def finish(self, win, reason):
        if self.end_ms > 0 or self.outcome:
            return
        self.end_win = win
        self.reason = reason
        self.end_ms = self.win_delay if win else 1300
