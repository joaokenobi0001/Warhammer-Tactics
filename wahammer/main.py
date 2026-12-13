"""Entry point da versão 3D (Ursina)."""

from ursina import Ursina, window, color
from app import GameApp3D

app = Ursina(title='Warhammer 40.000 - Batalha Tática 3D', size=(1000, 700))
window.color = color.rgb32(11, 19, 43)
GameApp3D()
app.run()