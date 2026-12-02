# BL1 Menu Music — Borderlands 2

**[English](#english) · [Español](#español)**

---

## English

A mod for **Borderlands 2** made with the [willow2 Python SDK](https://github.com/bl-sdk/willow2-mod-manager).

### What it does
- Plays the **Borderlands 1 main menu music** in the Borderlands 2 main menu, in a loop.
- The BL2 menu music is silenced while it plays: **never both at once**.
- Disable the mod (or its option) and the BL2 music comes back right away; enable it again and the BL1 music returns.
- Like the game's own audio, the music pauses when the game window is in the background (it starts again from the beginning when you come back).
- When you load into the game, the BL1 music stops and the game plays its normal music.

### Requirements
- [willow2 SDK for Borderlands 2](https://bl-sdk.github.io/willow2-mod-db/) (v3.8 or newer).
- **Borderlands Game of the Year Enhanced** installed in any of your Steam libraries. The music is read from your own copy of the game (`Music_WAV.upk`); **no audio is included in this mod**. The first time it takes a few seconds to prepare the music; after that it is cached.
- A 64-bit Windows (or Proton). BL2 is 32-bit, so the music is decoded once by the small included helper `ogg2wav.exe` (source in `herramienta/ogg2wav.c`) using BL1's own Vorbis library.

### Installation
1. Install the willow2 SDK.
2. Copy `BL1MenuMusic.sdkmod` into the game's `sdk_mods` folder.
3. Start the game. The mod is **enabled by default**; you can turn it off in **Mods** on the main menu.

**Linux / Steam Deck:** launch option `WINEDLLOVERRIDES="ddraw=n,b" %command%`.

### Notes
- If Borderlands GOTY Enhanced is not found, the mod does nothing and the normal BL2 music plays.
- Uninstall: delete `BL1MenuMusic.sdkmod` (and, if you want, the `sdk_mods/settings/BL1MenuMusic` cache folder).

---

## Español

Mod para **Borderlands 2** hecho con el [SDK de Python willow2](https://github.com/bl-sdk/willow2-mod-manager).

### Qué hace
- Pone la **música del menú principal de Borderlands 1** en el menú principal de Borderlands 2, en bucle.
- Mientras suena, la música del menú de BL2 se silencia: **nunca suenan las dos a la vez**.
- Si desactivas el mod (o su opción), vuelve al tiro la música de BL2; al activarlo de nuevo, vuelve la de BL1.
- Igual que el audio del juego, la música se pausa cuando la ventana del juego queda en segundo plano (al volver empieza otra vez desde el principio).
- Al entrar a la partida se apaga la de BL1 y el juego sigue con su música normal.

### Requisitos
- [SDK willow2 para Borderlands 2](https://bl-sdk.github.io/willow2-mod-db/) (v3.8 o superior).
- **Borderlands Game of the Year Enhanced** instalado en cualquiera de tus bibliotecas de Steam. La música se lee de tu propia copia del juego (`Music_WAV.upk`); **el mod no incluye audio**. La primera vez tarda unos segundos en preparar la música; después queda guardada.
- Windows de 64 bits (o Proton). BL2 es de 32 bits, así que la música la convierte una sola vez el pequeño ayudante incluido `ogg2wav.exe` (código en `herramienta/ogg2wav.c`) con la biblioteca Vorbis del propio BL1.

### Instalación
1. Instala el SDK willow2.
2. Copia `BL1MenuMusic.sdkmod` en la carpeta `sdk_mods` del juego.
3. Abre el juego. El mod viene **activado por defecto**; puedes apagarlo en **Mods** del menú principal.

**Linux / Steam Deck:** opción de lanzamiento `WINEDLLOVERRIDES="ddraw=n,b" %command%`.

### Notas
- Si no encuentra Borderlands GOTY Enhanced, el mod no hace nada y suena la música normal de BL2.
- Desinstalar: borra `BL1MenuMusic.sdkmod` (y, si quieres, la carpeta `sdk_mods/settings/BL1MenuMusic`).

---

Borderlands and its music belong to Gearbox Software / 2K. MIT License © 2026 Angel
