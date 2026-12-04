"""Convierte un archivo .mbtiles (TileMill) a una carpeta con mosaicos z/x/y.png para Leaflet.
Uso:  python mbtiles_a_carpeta.py ruta\\proyecto3.mbtiles tiles
MBTiles guarda las filas en orden TMS (de abajo hacia arriba); aqui se convierten a XYZ,
que es lo que lee Leaflet con la ruta tiles/{z}/{x}/{y}.png (sin la opcion tms)."""
import os, sqlite3, sys
from collections import Counter

if len(sys.argv) != 3:
    raise SystemExit('Uso: python mbtiles_a_carpeta.py archivo.mbtiles carpeta_destino')
origen, destino = sys.argv[1], sys.argv[2]
if not os.path.isfile(origen):
    raise SystemExit(f'No existe el archivo: {origen}')

con = sqlite3.connect(origen)
try:
    meta = dict(con.execute('SELECT name, value FROM metadata'))
except sqlite3.Error:
    meta = {}
for k in ('name', 'format', 'minzoom', 'maxzoom', 'bounds'):
    if k in meta: print(f'  {k}: {meta[k]}')

por_zoom = Counter()
total = 0
for z, x, fila_tms, datos in con.execute('SELECT zoom_level, tile_column, tile_row, tile_data FROM tiles'):
    y = (1 << z) - 1 - fila_tms          # TMS -> XYZ
    carpeta = os.path.join(destino, str(z), str(x))
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, f'{y}.png'), 'wb') as f:
        f.write(datos)
    por_zoom[z] += 1
    total += 1
con.close()
print('Mosaicos por nivel de zoom:')
for z in sorted(por_zoom): print(f'  zoom {z}: {por_zoom[z]}')
print(f'Total: {total} mosaicos en "{destino}"')
