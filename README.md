# Jackpot — Borderlands 2

**[English](#english) · [Español](#español)**

![Slot machines](capturas/tragamonedas-moxxi.png)

---

## English

A mod for **Borderlands 2** made with the [willow2 Python SDK](https://github.com/bl-sdk/willow2-mod-manager).

Every slot machine pull lands **three of a kind** and gives one of the best prizes. No more losing spins, no more two-of-a-kind.

| Slot machine | Prizes |
|---|---|
| **Moxxi's slot machines** (pay with cash) | 3 Vault symbols → **legendary weapon** (50%) · 3 "3 Bar" → **eridium jackpot** (50%) |
| **Tiny Tina's eridium slot machines** (*Tiny Tina's Assault on Dragon Keep* DLC) | 3 Vault symbols → **pearlescent weapon** (100%) |
| Any other slot machine | Losing and two-of-a-kind results are removed; low prizes too |

- Works on every map: machines are adjusted when you enter the map where they are.
- Disabling the mod restores the original odds.
- Not tested: slot machines from DLCs not listed above.

### Installation
1. Install the [willow2 SDK for Borderlands 2](https://bl-sdk.github.io/willow2-mod-db/) (v3.8 or newer).
2. Copy `Jackpot.sdkmod` into the game's `sdk_mods` folder.
3. Start the game, open **Mods** on the main menu and enable **Jackpot**.

**Linux / Steam Deck:** the SDK needs the Windows version of the game. In Steam → Properties → Compatibility, force **Proton**, and add this launch option:
```
WINEDLLOVERRIDES="ddraw=n,b" %command%
```
If the game gets stuck on a black screen at startup, add `-nostartupmovies` at the end.

### Notes
- Recommended for offline / single-player.
- Uninstall: delete `Jackpot.sdkmod`. Your save is not modified by the mod itself.
- Also by me: **Lucky Player** for Borderlands 2 (every boss drops its own legendary).

---

## Español

Mod para **Borderlands 2** hecho con el [SDK de Python willow2](https://github.com/bl-sdk/willow2-mod-manager).

Cada tirada de las tragamonedas saca **3 figuras iguales** y da uno de los mejores premios. Se acabaron las tiradas perdidas y los "2 iguales".

| Tragamonedas | Premios |
|---|---|
| **Tragamonedas de Moxxi** (se pagan con dinero) | 3 Vault → **arma legendaria** (50 %) · 3 "3 Bar" → **jackpot de eridio** (50 %) |
| **Tragamonedas de eridio de Tiny Tina** (DLC *Tiny Tina's Assault on Dragon Keep*) | 3 Vault → **arma perlada** (100 %) |
| Cualquier otra tragamonedas | Se quitan las tiradas perdidas, los "2 iguales" y los premios bajos |

- Funciona en todos los mapas: las máquinas se ajustan al entrar al mapa donde están.
- Al desactivar el mod vuelven las probabilidades originales.
- Sin probar: tragamonedas de DLC que no están en la lista.

### Instalación
1. Instala el [SDK willow2 para Borderlands 2](https://bl-sdk.github.io/willow2-mod-db/) (v3.8 o superior).
2. Copia `Jackpot.sdkmod` en la carpeta `sdk_mods` del juego.
3. Abre el juego, entra a **Mods** en el menú principal y activa **Jackpot**.

**Linux / Steam Deck:** el SDK necesita la versión de Windows del juego. En Steam → Propiedades → Compatibilidad, fuerza **Proton** y agrega esta opción de lanzamiento:
```
WINEDLLOVERRIDES="ddraw=n,b" %command%
```
Si el juego se queda en pantalla negra al arrancar, agrega `-nostartupmovies` al final.

### Notas
- Recomendado para jugar sin conexión / un jugador.
- Desinstalar: borra `Jackpot.sdkmod`. El mod no modifica tu partida por sí mismo.
- También mío: **Lucky Player** para Borderlands 2 (cada jefe suelta su propia legendaria).

---

MIT License © 2026 Angel
