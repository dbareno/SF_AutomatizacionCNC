from logic.autoguiactions import PyAutoGUIMouse, MessageBox, ScreenShot
import time

self=PyAutoGUIMouse()
print(PyAutoGUIMouse.size(self))
location_coordinates=PyAutoGUIMouse.mouse_locate(self)
x= location_coordinates[0]
y= location_coordinates[1]
button='right'
PyAutoGUIMouse.mouse_move_relative(self, x, y)
self=MessageBox()
MessageBox.message_confirmation(self, text='confirmar', title='ventana de confirmación', buttons=['a', 'b'])
self=ScreenShot()
route='images/'
ScreenShot.screenshot_location(self, route)