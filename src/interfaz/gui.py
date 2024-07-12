import PySimpleGUI as psg
import datetime as dt
import time


class AppHornoComplex:    
    def __init__(self, logo, title, width, height,logica,M33_5A,M33_5B,M33_5C,M35,M23,BOTTERO):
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
        self.cnc_33_5B = M33_5B
        self.cnc_33_5C = M33_5C
        self.cnc_35 = M35
        self.cnc_23 = M23
        self.cnc_BOTTERO = BOTTERO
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
        M33_5A_tittle = psg.Text(text='Master 33_5A', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((250, 0), (0,0)))
        M33_5B_tittle = psg.Text(text='Master 33_5B', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((280, 0), (0,0)))
        M33_5C_tittle = psg.Text(text='Master 33_5C', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((280, 0), (0,0)))
        M35_tittle = psg.Text(text='Master 35', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((280, 0), (0,0)))
        M23_tittle = psg.Text(text='Master 23', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((315, 0), (0,0)))
        BOTERO_tittle = psg.Text(text='BOTTERO', font=self.titles_font, text_color=self.titles_color,justification='center', pad=((315, 0), (0,0)))
        
        M33_5A =psg.Image(self.cnc_33_5A, key='-HORNO-', pad=((230,0), (0,0)))
        M33_5B =psg.Image(self.cnc_33_5B, key='-HORNO-', pad=((240,0), (0,0)))
        M33_5C =psg.Image(self.cnc_33_5C, key='-HORNO-', pad=((230,0), (0,0)))
        M35 =psg.Image(self.cnc_35, key='-HORNO-', pad=((230,0), (0,0)))
        M23 =psg.Image(self.cnc_23, key='-HORNO-', pad=((240,0), (0,0)))
        BOTTERO =psg.Image(self.cnc_BOTTERO, key='-HORNO-', pad=((230,0), (0,0)))
        #data = [["10975835","LDD","VP05"],
                #["10975835","POS","VP01"],["10975835","PBS","VP03"]]
        #TABLAS
        #to_do = psg.Table(values=data, headings=["Orden", "Tipo de Pieza", "Cristal"], auto_size_columns=False, num_rows=10, justification="center", key="-TABLE-",font=self.default_font)

        #lista_escenarios = psg.Combo(list(['. . .','Escenario Calidad','Escenario Troughput']),key='-ESCENARIOS-', pad=((0,0),(0,0)),size = (30,8),enable_events=True,background_color=self.bg_color)
        #ajustar_button= psg.Button('Ajustar', key='-AJUSTAR-', pad=((0,0),(0,0)),button_color=self.banner_color, border_width=1, mouseover_colors=self.bg_color,size =(10,0),font=self.default_font)

        body = psg.Column([[M33_5A_tittle,M33_5B_tittle,M33_5C_tittle],[M33_5A,M33_5B,M33_5C],
                           [M35_tittle,M23_tittle,BOTERO_tittle],[M35,M23,BOTTERO]],
                                        element_justification = 'left',expand_y=True)

        layout = [banner,[body],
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
                       


