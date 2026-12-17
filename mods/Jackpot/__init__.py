# Jackpot - Borderlands 2
# Las tragamonedas siempre sacan 3 iguales: cada tirada da premio.
# Cómo: cada tragamonedas tiene un sorteo (Behavior_RandomBranch) cuyas salidas avisan el resultado
# con un evento ("Cherry", "Vault", "3Bar"...). Se anula el peso de las salidas que NO son 3 iguales
# ("2Match..." y "Random") y de los demás premios (cerezas, 1 Bar, 2 Bar, bandidos, piernas, Marcus, sietes).
# Moxxi: 3 Vault (arma legendaria) y 3 "3 Bar" (eridio), 50 % cada uno.
# Tiny Tina (eridio): solo 3 Vault (arma perlada), 100 %.
# MIT License (c) 2026 Angel - ver LICENSE
import time
from pathlib import Path
from typing import Any

import unrealsdk
from mods_base import build_mod, hook
from unrealsdk.hooks import Type
from unrealsdk.unreal import BoundFunction, UObject, WrappedStruct

REGISTRO = Path(__file__).parent / "registro.txt"
_originales: dict[str, list[float]] = {}  # sorteo -> pesos originales (para desactivar)
_estado: dict[str, Any] = {"mundo": None, "desde": 0.0, "revisar": 0.0, "ult": 0.0}

# Mapas de paso (pantallas de carga y menú): ahí el juego está cargando y borrando objetos,
# y tocar las máquinas en ese momento puede cerrarlo (reporte de Nexus, 2026-12-12).
DE_PASO = {"fakeentry", "fakeentry_p", "loader", "entry", "menumap", "none"}
ESPERA = 5.0     # segundos con el jugador ya en el mapa antes de tocar algo
CADA = 10.0      # segundos entre revisiones


def log(msg: str, consola: bool = False) -> None:
    if consola or msg.startswith("ERROR"):
        print(f"[Jackpot] {msg}")
    try:
        with REGISTRO.open("a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass


# Resultados que se quitan además de los que no son 3 iguales (decisión del autor: premios bajos).
QUITAR = {"cherry", "1bar", "2bar", "bandit", "leg", "marcus", "seven"}


# Premios que se dejan en cada máquina conocida (el resto se quita). Mismo nombre, distinto premio:
#   Moxxi (dinero):          Vault = arma legendaria, 3Bar = eridio
#   Tiny Tina (eridio):      Vault = arma perlada (100 %)
PERMITIDOS = {
    "gd_slotmachine.slotmachine": {"vault", "3bar"},
    "gd_aster_eridiumslotmachine": {"vault"},
}


def _es_perdida(evento: str, maquina: str = "") -> bool:
    e = evento.lower()
    m = maquina.lower()
    for clave, dejar in PERMITIDOS.items():
        if m.startswith(clave):
            return e not in dejar
    # máquina desconocida (otros DLC): se quitan los que no son 3 iguales y los premios bajos
    return e.startswith("2match") or e == "random" or e in QUITAR


def _eventos_de_salidas(datos: list, links: list, idx: int) -> dict[int, str]:
    """Para un sorteo: número de salida -> nombre del evento que dispara."""
    ol = datos[idx].OutputLinks.ArrayIndexAndLength
    ini, n = ol >> 16, ol & 0xFFFF
    res: dict[int, str] = {}
    for k in range(ini, ini + n):
        v = links[k].LinkIdAndLinkedBehavior
        sal, dest = (v >> 24) & 0xFF, v & 0xFFFF
        b = datos[dest].Behavior
        if b is not None and b.Class.Name == "Behavior_RemoteCustomEvent":
            res[sal] = str(b.CustomEventName)
    return res


def _maquinas() -> list[UObject]:
    defs = []
    for d in unrealsdk.find_all("InteractiveObjectDefinition", exact=False):
        try:
            if "slot" in d._path_name().lower() and d.BehaviorProviderDefinition is not None:
                defs.append(d)
        except Exception:
            pass
    return defs


def _escribir(b: UObject, pesos: list[float]) -> None:
    """Cambia los números en su lugar: reemplazar la lista obligaría al juego a mover memoria."""
    lista = b.Conditions
    if len(lista) != len(pesos):
        return
    for i, w in enumerate(pesos):
        if lista[i] != w:
            lista[i] = w


def _aplicar() -> None:
    for d in _maquinas():
        try:
            for seq in d.BehaviorProviderDefinition.BehaviorSequences:
                datos = list(seq.BehaviorData2)
                links = list(seq.ConsolidatedOutputLinkData)
                for i, bd in enumerate(datos):
                    b = bd.Behavior
                    if b is None or b.Class.Name != "Behavior_RandomBranch":
                        continue
                    eventos = _eventos_de_salidas(datos, links, i)
                    if not any(e.lower().startswith("2match") or e.lower() == "random" for e in eventos.values()):
                        continue  # no es el sorteo de premios (p. ej. el de las figuras)
                    clave = b._path_name()
                    pesos = list(b.Conditions)
                    _originales.setdefault(clave, pesos[:])
                    # Los premios que quedan se reparten por igual (en Moxxi: 2 premios = 50 % cada uno).
                    maq = d._path_name()
                    originales = _originales[clave]
                    nuevos = [0.0 if _es_perdida(eventos.get(s, ""), maq) or w <= 0 else 1.0
                              for s, w in enumerate(originales)]
                    if nuevos != pesos:
                        _escribir(b, nuevos)
                        quitados = [eventos[s] for s in eventos if _es_perdida(eventos[s], maq)]
                        log(f"{d._path_name()}: sin {quitados}", consola=True)
        except Exception as e:
            log(f"ERROR {d._path_name()}: {e!r}")


def _restaurar() -> None:
    for clave, pesos in _originales.items():
        try:
            _escribir(unrealsdk.find_object("Behavior_RandomBranch", clave), pesos)
        except Exception:
            pass


@hook("WillowGame.WillowPlayerController:PlayerTick", Type.POST)
def on_tick(obj: UObject, _a: WrappedStruct, _r: Any, _f: BoundFunction) -> None:
    """Las máquinas se cargan con cada mapa (y las de DLC solo en su mapa): se revisa ya dentro."""
    ahora = time.monotonic()
    if ahora < _estado["revisar"]:
        return
    _estado["revisar"] = ahora + 1.0
    try:
        # Sin personaje (menú, cargas) no se consulta ni se toca nada.
        mapa = "" if obj.Pawn is None or obj.WorldInfo is None else str(obj.WorldInfo.GetMapName(True))
        # Ojo: la ruta de WorldInfo no sirve, en BL2 siempre es "Loader" sea cual sea el mapa.
        if not mapa or mapa.lower() in DE_PASO:
            _estado["mundo"] = None
            return
        if mapa != _estado["mundo"]:
            _estado.update(mundo=mapa, desde=ahora, ult=0.0)
            log(f"Mapa: {mapa}")
        if ahora - _estado["desde"] < ESPERA or (_estado["ult"] and ahora - _estado["ult"] < CADA):
            return
        _estado["ult"] = ahora
        _aplicar()
    except Exception as e:
        log(f"ERROR: {e!r}")


def _al_activar() -> None:
    """No se toca nada aquí (puede ser el menú o una carga): lo hace on_tick al estar en un mapa."""
    _estado.update(mundo=None, revisar=0.0, ult=0.0)


log("=== Jackpot cargado 1.0.1")
build_mod(on_enable=_al_activar, on_disable=_restaurar)
