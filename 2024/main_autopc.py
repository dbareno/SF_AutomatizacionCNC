from logic.autoguiactions import PyAutoGUIMouse, MessageBox, ScreenShot
import time

self=PyAutoGUIMouse() #inicializar clase
print(PyAutoGUIMouse.size(self)) #definir tamaños de pantalla 
location_coordinates=PyAutoGUIMouse.mouse_locate(self) #Definir posición x,y en la ubicación actual del mouse
x= location_coordinates[0] #extraer la coordenada x de la funcion mouse_locate
y= location_coordinates[1] #extraer la coordenada y de la funcion mouse_locate
#button='right' 
PyAutoGUIMouse.mouse_move_relative(self, x, y) #movimiento relativo a la ubicación actual
self=MessageBox() #inicializar clases de cajas de confirmación 
MessageBox.message_confirmation(self, text='confirmar', title='ventana de confirmación', buttons=['a', 'b']) #promt de confirmación con opciones a y b
self=ScreenShot() #inicializar clase para importar imagenes
route='images/' #ruta de cargue de imagenes
ScreenShot.screenshot_location(self, route)  #encontrar imagen en pantalla