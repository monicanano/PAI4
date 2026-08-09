#!/usr/bin/env python3
"""
# Bucle principal en su forma más elemental
inicializar()
while not salir:
    entrada = procesar_entrada()   # teclado, mouse, gamepad, red
    actualizar(entrada)            # lógica del juego: mover, colisionar, decidir
    presentar()                    # dibujar el fotograma y reproducir audio
finalizar()

Instalación:  pip install pygame
Ejecución:    python3 bucle_pygame.py
"""
import math, random
import pygame

ANCHO, ALTO, FPS = 800, 450, 60
VEL, R_JUG, R_MONEDA = 260, 14, 10
juego = {}

def _crear_beep():
    """Sonido de recogida generado por código, sin archivos externos."""
    sr, dur, freq = 22050, 0.12, 880
    buf = bytearray()
    for i in range(int(sr * dur)):
        v = int((1 - i / (sr * dur)) * 0.5 * 32767 * math.sin(2 * math.pi * freq * i / sr))
        buf += v.to_bytes(2, "little", signed=True) * 2      # estéreo, 16 bits
    return pygame.mixer.Sound(buffer=bytes(buf))

def inicializar():
    pygame.init()
    pygame.mixer.init(frequency=22050, size=-16, channels=2)
    juego["pantalla"] = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Bucle principal — pygame")
    juego["reloj"]  = pygame.time.Clock()
    juego["fuente"] = pygame.font.SysFont(None, 30)
    juego["beep"]   = _crear_beep()
    juego["jugador"] = pygame.Vector2(ANCHO / 2, ALTO / 2)
    juego["monedas"] = [pygame.Vector2(random.randint(20, ANCHO - 20),
                                       random.randint(20, ALTO - 20)) for _ in range(5)]
    juego["puntos"] = 0
    juego["sonido"] = False
    juego["salir"]  = False
    juego["dt"]     = 0.0
    pygame.joystick.init()                                   # gamepad (opcional)
    juego["pad"] = pygame.joystick.Joystick(0) if pygame.joystick.get_count() else None
    if juego["pad"]: juego["pad"].init()

def procesar_entrada():                    # teclado, mouse, gamepad, red
    return {
        "eventos":   pygame.event.get(),
        "teclas":    pygame.key.get_pressed(),
        "raton":     pygame.mouse.get_pressed()[0],
        "raton_pos": pygame.Vector2(pygame.mouse.get_pos()),
        "pad":       (juego["pad"].get_axis(0), juego["pad"].get_axis(1))
                     if juego["pad"] else (0.0, 0.0),
    }

def _recoger(moneda):
    juego["monedas"].remove(moneda)
    juego["monedas"].append(pygame.Vector2(random.randint(20, ANCHO - 20),
                                           random.randint(20, ALTO - 20)))
    juego["puntos"] += 1
    juego["sonido"] = True                 # presentar() reproducirá el audio

def actualizar(entrada):                   # mover, colisionar, decidir
    for ev in entrada["eventos"]:          # decidir: salir
        if ev.type == pygame.QUIT: juego["salir"] = True
    if entrada["teclas"][pygame.K_ESCAPE]: juego["salir"] = True

    # mover: teclado + gamepad
    t = entrada["teclas"]
    dx = (t[pygame.K_d] or t[pygame.K_RIGHT])  - (t[pygame.K_a] or t[pygame.K_LEFT])
    dy = (t[pygame.K_s] or t[pygame.K_DOWN])   - (t[pygame.K_w] or t[pygame.K_UP])
    px, py = entrada["pad"]
    if abs(px) > 0.15: dx += px
    if abs(py) > 0.15: dy += py
    mov = pygame.Vector2(dx, dy)
    if mov.length_squared():
        if mov.length() > 1: mov = mov.normalize()
        juego["jugador"] += mov * VEL * juego["dt"]
    j = juego["jugador"]
    j.x = min(max(j.x, R_JUG), ANCHO - R_JUG)
    j.y = min(max(j.y, R_JUG), ALTO - R_JUG)

    # colisionar: jugador-moneda y clic de ratón sobre monedas
    for mon in juego["monedas"][:]:
        if (j - mon).length() < R_JUG + R_MONEDA: _recoger(mon)
        elif entrada["raton"] and (entrada["raton_pos"] - mon).length() < R_MONEDA + 4:
            _recoger(mon)

def presentar():                           # dibujar fotograma y reproducir audio
    p = juego["pantalla"]
    p.fill((22, 26, 34))
    for mon in juego["monedas"]:
        pygame.draw.circle(p, (255, 200, 60), (int(mon.x), int(mon.y)), R_MONEDA)
    j = juego["jugador"]
    pygame.draw.circle(p, (90, 200, 120), (int(j.x), int(j.y)), R_JUG)
    p.blit(juego["fuente"].render(f"Puntos: {juego['puntos']}  ·  WASD/flechas, clic, ESC salir",
                                  True, (240, 240, 240)), (12, 10))
    pygame.display.flip()                  # dibujar el fotograma
    if juego["sonido"]:                    # reproducir audio
        juego["beep"].play()
        juego["sonido"] = False
    juego["dt"] = juego["reloj"].tick(FPS) / 1000.0

def finalizar():
    pygame.quit()
    print(f"¡Partida terminada! Puntos: {juego['puntos']}")

def main():
    inicializar()
    try:
        while not juego["salir"]:
            entrada = procesar_entrada()   # teclado, mouse, gamepad, red
            actualizar(entrada)            # mover, colisionar, decidir
            presentar()                    # dibujar fotograma y audio
    finally:
        finalizar()

if __name__ == "__main__":
    main()
