"""BL1 Menu Music: plays the Borderlands 1 main menu music in the Borderlands 2 main menu.

The music is read from the player's own Borderlands (GOTY Enhanced) install; no audio is shipped.
BL2 is 32-bit and BL1's Vorbis decoder is 64-bit, so decoding runs once in ogg2wav.exe (included).
MIT License (c) 2026 Angel
"""
import ctypes
import struct
import subprocess
import sys
import threading
import zipfile
import time
from pathlib import Path
from typing import Any

import unrealsdk
from mods_base import SETTINGS_DIR, BoolOption, build_mod, hook
from unrealsdk.hooks import Block, Type

AQUI = Path(__file__).parent
CACHE = SETTINGS_DIR / "BL1MenuMusic"
WAV = CACHE / "bl1_menu.wav"
CARPETAS_BL1 = ("BorderlandsGOTYEnhanced", "Borderlands GOTY Enhanced")
PAQUETE = Path("WillowGame/CookedPC/Packages/Audio/Music_WAV.upk")
DLL_VORBIS = Path("Binaries/Win64/libvorbisfile_64.dll")
PISTA = "Main_Menu_Music_01"


def log(msg: str) -> None:
    print(f"[BL1MenuMusic] {msg}")


# ------------------------------------------------------------------ locate BL1
def _bibliotecas() -> list[Path]:
    # sys.executable = <BL2>/Binaries/Win32/Borderlands2.exe
    comunes = Path(sys.executable).resolve().parents[3]  # .../steamapps/common
    libs = [comunes]
    vdf = comunes.parent / "libraryfolders.vdf"
    try:
        for linea in vdf.read_text(encoding="utf-8", errors="ignore").splitlines():
            linea = linea.strip()
            if linea.startswith('"path"'):
                ruta = linea.split('"')[3].replace("\\\\", "\\")
                if ruta.startswith("/"):  # Linux path seen from Proton
                    ruta = "Z:" + ruta.replace("/", "\\")
                libs.append(Path(ruta) / "steamapps" / "common")
    except OSError:
        pass
    return libs


def buscar_bl1() -> Path | None:
    for lib in _bibliotecas():
        for nombre in CARPETAS_BL1:
            if (lib / nombre / PAQUETE).is_file():
                return lib / nombre
    return None


# ------------------------------------------------------------------ extract the Ogg from the BL1 package
def extraer_ogg(upk: Path) -> bytes:
    d = upk.read_bytes()
    p = [0]

    def i32() -> int:
        v = struct.unpack_from("<i", d, p[0])[0]
        p[0] += 4
        return v

    def fstr() -> str:
        n = i32()
        if n < 0:
            s = d[p[0]:p[0] - 2 * n].decode("utf-16le")
            p[0] += -2 * n
        else:
            s = d[p[0]:p[0] + n].decode("latin1")
            p[0] += n
        return s.rstrip("\0")

    p[0] = 12
    fstr()
    i32()
    nc, no, ec, eo = i32(), i32(), i32(), i32()
    p[0] = no
    nombres = []
    for _ in range(nc):
        nombres.append(fstr())
        p[0] += 8
    p[0] = eo
    for _ in range(ec):
        p[0] += 12
        nm = i32()
        p[0] += 4 + 4 + 8
        size, off = i32(), i32()
        i32()
        nn = i32()
        p[0] += 4 * nn + 16 + 4
        if nombres[nm] == PISTA:
            blk = d[off:off + size]
            i = blk.find(b"OggS")
            j = i
            while blk[j:j + 4] == b"OggS":
                ns = blk[j + 26]
                j += 27 + ns + sum(blk[j + 27:j + 27 + ns])
            return blk[i:j]
    raise ValueError(f"{PISTA} not found in {upk}")


def _ogg2wav() -> Path:
    """ogg2wav.exe cannot run from inside a .sdkmod (zip): copy it out to the cache folder."""
    exe = AQUI / "ogg2wav.exe"
    if exe.is_file():
        return exe
    copia = CACHE / "ogg2wav.exe"
    zip_ruta = next(p for p in AQUI.parents if p.suffix == ".sdkmod")
    with zipfile.ZipFile(zip_ruta) as z:
        nombre = next(n for n in z.namelist() if n.endswith("ogg2wav.exe"))
        copia.write_bytes(z.read(nombre))
    return copia


def preparar() -> bool:
    if WAV.is_file():
        return True
    bl1 = buscar_bl1()
    if bl1 is None:
        log("Borderlands GOTY Enhanced not found in any Steam library.")
        return False
    CACHE.mkdir(parents=True, exist_ok=True)
    ogg = CACHE / "bl1_menu.ogg"
    tmp = CACHE / "bl1_menu.tmp"
    ogg.write_bytes(extraer_ogg(bl1 / PAQUETE))
    r = subprocess.run([str(_ogg2wav()), str(bl1 / DLL_VORBIS), str(ogg), str(tmp)],
                       capture_output=True, timeout=120, creationflags=0x08000000)  # CREATE_NO_WINDOW
    ogg.unlink(missing_ok=True)
    if r.returncode != 0 or not tmp.is_file():
        log(f"ogg2wav failed (code {r.returncode}): {r.stderr.decode(errors='ignore').strip()}")
        tmp.unlink(missing_ok=True)
        return False
    tmp.replace(WAV)
    log(f"Music prepared from {bl1}")
    return True


# ------------------------------------------------------------------ playback (winmm, works on Windows and Proton)
SND_ASYNC, SND_NODEFAULT, SND_LOOP, SND_FILENAME = 0x1, 0x2, 0x8, 0x20000
_estado: dict[str, Any] = {"sonando": False, "listo": None, "en_menu": False, "preparando": False}


def _sonar() -> None:
    if _estado["sonando"] or not _estado["en_menu"] or not mod.is_enabled or not op_activo.value:
        return
    ctypes.windll.winmm.PlaySoundW(str(WAV), None, SND_FILENAME | SND_ASYNC | SND_LOOP | SND_NODEFAULT)
    _estado["sonando"] = True


def _preparar_en_fondo() -> None:
    try:
        _estado["listo"] = preparar()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR preparing music: {e!r}")
        _estado["listo"] = False
    _estado["preparando"] = False
    if _estado["listo"]:
        _sonar()


def tocar() -> None:
    """Starts the BL1 music. Returns at once; the first time it is prepared in the background."""
    if _estado["listo"] is None:
        if not _estado["preparando"]:
            _estado["preparando"] = True
            threading.Thread(target=_preparar_en_fondo, daemon=True).start()
        return
    if _estado["listo"]:
        _sonar()


def parar() -> None:
    if _estado["sonando"]:
        ctypes.windll.winmm.PlaySoundW(None, None, 0)
        _estado["sonando"] = False


def _usar_bl1() -> bool:
    # Fall back to BL2's own music if BL1 is not available. If BL2's music was brought back in this
    # menu (mod turned off), BL1 only starts after _callar_bl2() has stopped it.
    return op_activo.value and _estado["listo"] is not False and not _estado.get("bl2_sonando")


def _musica_bl2() -> None:
    """Lets BL2's own menu music play again (used when the BL1 music is turned off in the menu)."""
    for m in unrealsdk.find_all("FrontendGFxMovie", exact=False):
        if not m.Name.startswith("Default__"):
            _estado["permitir"] = True
            try:
                m.StartMenuMusic()
                _estado["bl2_sonando"] = True
            except Exception as e:  # noqa: BLE001
                log(f"ERROR restoring BL2 menu music: {e!r}")
            finally:
                _estado["permitir"] = False
            return


def _callar_bl2() -> bool:
    """Stops the BL2 menu music we restored. True if it is (or already was) quiet."""
    if not _estado.get("bl2_sonando"):
        return True
    candidatos = [ev for ev in unrealsdk.find_all("AkEvent", exact=False) if "mus_mainmenu" in ev.Name.lower()]
    if not candidatos:
        log("Could not find BL2's menu music event to stop it.")
        return False
    evento = candidatos[0]
    def sonando() -> list[Any]:
        return [c for c in unrealsdk.find_all("AkComponent", exact=False)
                if not c.Name.startswith("Default__") and any(c.IsPlayingEvent(ev) for ev in candidatos)]

    comps = sonando()
    if not comps:
        log("No AkComponent found playing the BL2 menu music.")
        return False
    # The menu music belongs to the WorldSoundManager; this stops the events it is playing.
    # (IsPlayingEvent keeps answering True afterwards even though it is silent, so it is not rechecked.)
    parada = False
    for comp in comps:
        dueno = comp.Owner
        try:
            if dueno is not None and dueno.Class._inherits(unrealsdk.find_class("WorldSoundManager")):
                dueno.StaticStopWorldAkEvents()
                parada = True
        except Exception as e:  # noqa: BLE001
            log(f"ERROR StaticStopWorldAkEvents: {e!r}")
    if not parada:
        log("Could not stop the BL2 menu music.")
        return False
    log("BL2 menu music stopped.")
    _estado["bl2_sonando"] = False
    return True


# ------------------------------------------------------------------ hooks
@hook("WillowGame.FrontendGFxMovie:StartMenuMusic", Type.PRE)
def _menu_musica(*_: Any) -> Any:
    _estado["en_menu"] = True
    if _estado.get("permitir") or not _usar_bl1():
        return None
    tocar()
    return Block


_vigia = {"t": 0.0}


def _con_foco() -> bool:
    """True if the foreground window belongs to the game."""
    try:
        u32 = ctypes.windll.user32
        pid = ctypes.c_ulong(0)
        u32.GetWindowThreadProcessId(u32.GetForegroundWindow(), ctypes.byref(pid))
        return pid.value == ctypes.windll.kernel32.GetCurrentProcessId()
    except Exception:  # noqa: BLE001
        return True


@hook("WillowGame.WillowPlayerController:PlayerTick", Type.POST)
def _tick(obj: Any, *_: Any) -> None:
    ahora = time.monotonic()
    if ahora - _vigia["t"] < 1.0:
        return
    _vigia["t"] = ahora
    try:
        mapa = str(obj.WorldInfo.GetStreamingPersistentMapName()).lower()
    except Exception as e:  # noqa: BLE001
        log(f"ERROR reading map name: {e!r}")
        return
    if mapa == "menumap":
        if not _estado["en_menu"]:
            log("Main menu detected")
        _estado["en_menu"] = True
        if not _con_foco():
            # BL2 mutes its own audio while the window is in the background: do the same.
            if _estado["sonando"]:
                parar()
                _estado["fondo"] = True
            return
        if _estado.get("fondo"):
            _estado["fondo"] = False
            log("Window focused again: BL1 music restarts.")
        if _usar_bl1():
            tocar()
    elif mapa and _estado["en_menu"]:
        _estado["en_menu"] = False
        _estado["bl2_sonando"] = False
        parar()


def _reanudar() -> None:
    if _estado["en_menu"] and op_activo.value and _callar_bl2():
        tocar()


def _al_cambiar(_op: Any, valor: bool) -> None:
    if not mod.is_enabled or not _estado["en_menu"]:
        return
    if not valor:
        parar()
        _musica_bl2()
    else:
        _reanudar()


op_activo = BoolOption("Play BL1 menu music", True, "Yes", "No", on_change_while_enabled=_al_cambiar,
                       description="Plays the Borderlands 1 main menu music in the main menu.")


def _al_desactivar() -> None:
    if _estado["sonando"]:
        parar()
        _musica_bl2()


mod = build_mod(options=[op_activo], hooks=[_menu_musica, _tick],
                on_enable=_reanudar, on_disable=_al_desactivar, auto_enable=True)
