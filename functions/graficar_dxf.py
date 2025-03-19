import ezdxf
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

# 1) Carga el DXF
doc = ezdxf.readfile(r"data_loader\mi_dibujo_transformado.dxf")
msp = doc.modelspace()

# 2) Configura la figura de Matplotlib
fig, ax = plt.subplots()

# 3) Crea el contexto de render (usa la info de layers, colors, etc. del doc)
ctx = RenderContext(doc)

# 4) Crea el backend para Matplotlib
backend = MatplotlibBackend(ax)

# 5) Crea el frontend que “traduce” entidades DXF -> backend
frontend = Frontend(ctx, backend)

# 6) Dibuja todas las entidades del Model Space
frontend.draw_layout(msp, finalize=True)

# Ajusta la vista
ax.set_aspect("equal")
plt.show()

###############