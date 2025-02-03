import pyautogui
import pymsgbox

class PyAutoGUIMouse():

    def size(self):
        resolution=pyautogui.size()
        return resolution
    
    def mouse_pos_confirmation(self, position_x: int, position_y: int):
        confirmation=pyautogui.onScreen(position_x, position_y)
        return confirmation
    
    def mouse_locate(self):
        location_coordinates=pyautogui.position()
        return location_coordinates
    
    def mouse_move_absolute(self, x: int, y: int):
        pyautogui.moveTo(x,y)

    def mouse_move_relative(self, x: int, y: int):
        pyautogui.move(x,y)

    def mouse_click(self, button: str, clicks: int, interval: float):
        pyautogui.click(button, clicks, interval)
    
    def mouse_double_click(self):
        pyautogui.doubleClick()
        
    def mouse_hold_click_absolute(self, x: int, y: int, button: str):
        pyautogui.dragTo(x, y, button) 
    
    def mouse_hold_click_relative(self, x: int, y: int, button: str):
        pyautogui.drag(x, y, button)
    
    def mouse_down(self, ticks: int):
        pyautogui.scroll(ticks)
    
class PyAutoGUIKeyboard():

    def keyboard_write(self, text: str, intervals: float):
        pyautogui.write(text, intervals)
    
    def keyboard_press(self, key: str, quantity: int):
        pyautogui.press(key, quantity)
    
    def keyboard_hold(self, key: str):
        pyautogui.keyDown(key)
    
    def keyboard_release(self, key: str):
        pyautogui.keyUp(self, key)
        
    def keyboard_hold(self, key: str):
        pyautogui.hold(key)
    
    """
    valid keys: ['\t', '\n', '\r', ' ', '!', '"', '#', '$', '%', '&', "'", '(',
    ')', '*', '+', ',', '-', '.', '/', '0', '1', '2', '3', '4', '5', '6', '7',
    '8', '9', ':', ';', '<', '=', '>', '?', '@', '[', '\\', ']', '^', '_', '`',
    'a', 'b', 'c', 'd', 'e','f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o',
    'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', '{', '|', '}', '~',
    'accept', 'add', 'alt', 'altleft', 'altright', 'apps', 'backspace',
    'browserback', 'browserfavorites', 'browserforward', 'browserhome',
    'browserrefresh', 'browsersearch', 'browserstop', 'capslock', 'clear',
    'convert', 'ctrl', 'ctrlleft', 'ctrlright', 'decimal', 'del', 'delete',
    'divide', 'down', 'end', 'enter', 'esc', 'escape', 'execute', 'f1', 'f10',
    'f11', 'f12', 'f13', 'f14', 'f15', 'f16', 'f17', 'f18', 'f19', 'f2', 'f20',
    'f21', 'f22', 'f23', 'f24', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9',
    'final', 'fn', 'hanguel', 'hangul', 'hanja', 'help', 'home', 'insert', 'junja',
    'kana', 'kanji', 'launchapp1', 'launchapp2', 'launchmail',
    'launchmediaselect', 'left', 'modechange', 'multiply', 'nexttrack',
    'nonconvert', 'num0', 'num1', 'num2', 'num3', 'num4', 'num5', 'num6',
    'num7', 'num8', 'num9', 'numlock', 'pagedown', 'pageup', 'pause', 'pgdn',
    'pgup', 'playpause', 'prevtrack', 'print', 'printscreen', 'prntscrn',
    'prtsc', 'prtscr', 'return', 'right', 'scrolllock', 'select', 'separator',
    'shift', 'shiftleft', 'shiftright', 'sleep', 'space', 'stop', 'subtract', 'tab',
    'up', 'volumedown', 'volumemute', 'volumeup', 'win', 'winleft', 'winright', 'yen',
    'command', 'option', 'optionleft', 'optionright']
    """

class MessageBox():

    def message_alert(self, text: str, title: str, button: str):
        pymsgbox.alert(text, title, button)
    
    def message_confirmation(self, text: str, title: str, buttons: list):
        pymsgbox.confirm(text, title, buttons)
    
    def message_password(self, text: str, title: str):
        pymsgbox.password(text, title, default='', mask='')
    
class ScreenShot():

    def screenshot(self, route=None):

        if route is None:
            obj_img=pyautogui.screenshot()
        elif route is str:
            img_saved=pyautogui.screenshot(route)
        else: 
            print('ruta no definida')
    
    def screenshot_location(self, route: str):
        x, y= pyautogui.locateCenterOnScreen(route)
        return x, y
    
    def pixel_color_match(self, x: int, y: int, rgb: tuple):
        state= pyautogui.pixelMatchesColor(x, y, rgb)
        return state
    


    


    
    





        


    
