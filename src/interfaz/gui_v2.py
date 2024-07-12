import PySimpleGUI as psg
import datetime as dt
import time
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from main_secuencia import mecanizados_por_cnc
from src.logica.logica import Logica


class AppHornoComplex:    
    def __init__(self, logo, title, width, height,logica,M33_5A,P_OK,P_NOOK,rojo,amarillo,verde,apagado):
        self.logica = logica
        self.banner_font = ("Segoe UI", 28, "bold")
        self.default_font = ("Segoe UI", 16)
        self.titles_font = ("Segoe UI", 18, "bold")
        self.subtitles_font = ("Segoe UI", 10)
        self.update_font = ("Segoe UI", 12)
        self.bg_color = '#eef5f6'
        self.banner_color = '#8fc5cf'
        self.titles_color = '#5F7A83'
        self.title = title
        self.logo = logo
        self.width = width
        self.height = height
        self.cnc_33_5A = M33_5A
        self.P_OK=P_OK
        self.P_NOOK=P_NOOK
        self.luz_roja= rojo
        self.luz_amarilla = amarillo
        self.luz_verde = verde
        self.luz_apagada = apagado
        self.window = self.construct_window()
    
    def update_banner(self, banner):
        banner.erase()
        banner.DrawText(self.title,(self.width/5,50),color='white', font=self.banner_font)
        banner.DrawImage(filename=self.logo, location=(20,0))
        #banner.DrawText(self.logica.fecha_actualizacion(), (self.width/2.15, 35), color='white', font=self.update_font)
        banner.DrawText('Actualización', (self.width/2.15, 60),color='white',font=self.update_font)
    

    def construct_window(self):
        new_theme = {"BACKGROUND": self.bg_color, "TEXT": psg.COLOR_SYSTEM_DEFAULT, "INPUT": psg.COLOR_SYSTEM_DEFAULT,
             "TEXT_INPUT": psg.COLOR_SYSTEM_DEFAULT, "SCROLL": psg.COLOR_SYSTEM_DEFAULT,
             "BUTTON": psg.OFFICIAL_PYSIMPLEGUI_BUTTON_COLOR, "PROGRESS": psg.COLOR_SYSTEM_DEFAULT, "BORDER": 1,
             "SLIDER_DEPTH": 1, "PROGRESS_DEPTH": 0
             }
        psg.theme_add_new('AGP', new_theme)
        psg.theme('AGP')
        
        banner = [psg.Graph(canvas_size=(self.width,100), graph_bottom_left=(0,100), graph_top_right=(self.width/2,0), 
                            expand_x=True, background_color=self.banner_color, key='-BANNER-')] # Banner should always have 100px height
    
        footer = [psg.Graph(canvas_size=(self.width,50), graph_bottom_left=(0,self.height), 
        graph_top_right=(self.width/2,(self.height-50)), 
                            expand_x=True, background_color=self.banner_color)] # Footer should always have 50px height
        
        #estado_actual_tittle = psg.Text(text='Escenarios', font=self.titles_font, text_color=self.titles_color,justification='center',pad=((0,0)(0,0)))
        #estado_actual=psg.Text(" ", key = "-TEMP1-",font=self.titles_font, pad=((0,0), (0,0)),border_width=3, relief='sunken', size = (5,0), justification='center')
        M33_5A_To_Do_Tittle = psg.Text(text='TO DO', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((270,0), (0,0)))
        M33_5A_Done_Tittle = psg.Text(text='DONE', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((465,0), (0,0)))
        Productividad_Tittle = psg.Text(text='STATUS\nPRODUCTIVIDAD', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((70,0), (180,0)))
        Inactividad_Tittle = psg.Text(text='STATUS\nINACTIVIDAD', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((70,0), (20,0)))
        

        M33_5A =psg.Image(self.cnc_33_5A, key='-HORNO-', pad=((200,0), (0,0)))
        P_OK =psg.Image(self.luz_apagada, key='-PROD-', pad=((100,0), (20,0)))
        luz_apagada1=psg.Image(self.luz_apagada, key='-LUZ1-', pad=((0,0), (0,0)))
        luz_apagada2=psg.Image(self.luz_apagada, key='-LUZ2-', pad=((0,0), (0,0)))
        luz_apagada3=psg.Image(self.luz_apagada, key='-LUZ3-', pad=((0,0), (0,0)))
       
        data = Logica.todo_list(mecanizados_por_cnc)
        data2 = [["10975835","LDD","VP05"],
                ["10975835","POS","VP01"]]
        #TABLAS
        to_do = psg.Table(values=data, headings=["Orden", "Tipo de Pieza", "Cristal"], auto_size_columns=False, num_rows=8, justification="center",
                        key="-TABLE-",font=self.default_font,pad=((100,0), (0,0)))
        done = psg.Table(values=data2, headings=["Orden", "Tipo de Pieza", "Cristal"], auto_size_columns=False, num_rows=8, justification="center", 
                        key="-TABLE-",font=self.default_font,pad=((100,0), (0,0)))

        #lista_escenarios = psg.Combo(list(['. . .','Escenario Calidad','Escenario Troughput']),key='-ESCENARIOS-', pad=((0,0),(0,0)),size = (30,8),enable_events=True,background_color=self.bg_color)
        #ajustar_button= psg.Button('Ajustar', key='-AJUSTAR-', pad=((0,0),(0,0)),button_color=self.banner_color, border_width=1, mouseover_colors=self.bg_color,size =(10,0),font=self.default_font)

        body_izq = psg.Column([[M33_5A],[M33_5A_To_Do_Tittle,M33_5A_Done_Tittle],[to_do,done]],
                                        element_justification = 'left', size=(1150,650))
        body_der = psg.Column([[Inactividad_Tittle],[luz_apagada1,luz_apagada2,luz_apagada3],[Productividad_Tittle],[P_OK]],
                                        element_justification = 'left',expand_y=True)


        layout = [banner,[body_izq,body_der],
                  [footer]]

        window = psg.Window(self.title, layout, 
                    resizable=False, finalize=True,
                    no_titlebar=False, keep_on_top=False, margins=(0,0))

        window.maximize()
        self.update_banner(banner[0])
        return window
    def ejecutar(self, window):
        while True:
            event, values = window.read(timeout=50)
            if event == psg.WIN_CLOSED or event == 'Cancel': # if user closes window or clicks cancel
                break
            inactividad = self.logica.leer_inactividad()
            self.logica.iluminar_inactividad(window, str(inactividad), self.luz_apagada, self.luz_roja,self.luz_amarilla,self.luz_verde)
            self.logica.status_productividad(window, self.P_OK, self.P_NOOK)          


