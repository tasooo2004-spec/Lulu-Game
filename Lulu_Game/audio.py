from config import *

try:
    pygame.mixer.init()
    SOUND_READY = True
except pygame.error:
    SOUND_READY = False

def load_sound(name, volume=0.7):
    if not SOUND_READY:
        return None
    path = os.path.join(ASSET, name)
    if not os.path.exists(path):
        return None
    try:
        s = pygame.mixer.Sound(path)
        s.set_volume(volume)
        return s
    except pygame.error:
        return None


SOUNDS = {
    "star": load_sound("star_collect.mp3", 0.5),
    "magnet": load_sound("magnet.mp3"),
    "key": load_sound("key.mp3"),
    "click": load_sound("click.mp3"),
    "win": load_sound("win.mp3"),
    "lose": load_sound("game_over.mp3"),
    "heart": load_sound("heart.mp3"),
    "chest": load_sound("chest.mp3"),
    "magic": load_sound("magic.mp3"),
    "boom": load_sound("sfx_boom.wav", 0.8),
    "hurt": load_sound("sfx_hurt.wav", 0.6),
    "throw": load_sound("sfx_throw.wav", 0.35),
    "bonk": load_sound("sfx_bonk.wav", 0.6),
    "jump": load_sound("sfx_jump.wav", 0.4),
    "pop": load_sound("sfx_pop.wav", 0.4),
}


class AudioManager:
    def __init__(self):
        self.sound_enabled = True
        self.music_enabled = True

    def sfx(self, name):
        s = SOUNDS.get(name)
        if self.sound_enabled and s:
            s.play()


    def start_music(self):
        if not SOUND_READY or not self.music_enabled:
            return
        path = os.path.join(ASSET, "background_music.mp3")
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(0.25)
                pygame.mixer.music.play(-1)
            except pygame.error:
                pass


    def set_music(self, on):
        self.music_enabled = on
        if not SOUND_READY:
            return
        if on:
            self.start_music()
        else:
            pygame.mixer.music.stop()


audio = AudioManager()
sfx = audio.sfx
