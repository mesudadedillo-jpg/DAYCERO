"""Las partes pesadas están en C. Se compilan solas la primera vez (hace falta gcc o clang)."""
import ctypes, os, shutil, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__))
def carga(nombre):
    c = os.path.join(AQUI, nombre + ".c"); so = os.path.join(AQUI, nombre + "_c.so")      # con _c para que Python no lo confunda con un módulo
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c):
        cc = shutil.which("gcc") or shutil.which("clang")
        if not cc: raise RuntimeError(f"falta un compilador de C para {nombre}.c")
        subprocess.run([cc, "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", c, "-o", so, "-lm"], check=True)
    return ctypes.CDLL(so)
