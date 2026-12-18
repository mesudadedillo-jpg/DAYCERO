"""Igual que prev_cabeza.py pero sin hornear texturas (solo forma, colores planos por etiqueta): para probar rápido."""
import sys; sys.path.insert(0, "/home/claude/gen")
import personaje
personaje.hornear = lambda *a, **k: None
exec(open("/home/claude/pruebas/prev_cabeza.py").read())
