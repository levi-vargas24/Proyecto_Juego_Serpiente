from tkinter import * 
from tkinter import messagebox
import random         
import os

Partes_Cuerpo = 5
Color_Serpiente = "#0AA866"
Color_Comida = "#C42424"
Color_Fondo = "#61545D"
juego_activo = True
modo_historia = False
nivel_actual = 0
nivel_dificultad = 0
nivel_mapa= 0
frutas_comidas = 0
niveles_historia = ["Fácil", "Normal", "Difícil"]
niveles_mapa = ["30 x 30","20 x 20","15 x 15"]
meta_frutas = 5

class Serpiente:
    def __init__(self):
        self.tamaño_cuerpo = Partes_Cuerpo
        self.coordenadas = []
        self.cuadrados = []

        for i in range(0, Partes_Cuerpo):
            self.coordenadas.append([0,0])

        for x, y in self.coordenadas:
            cuadrado = Lienzo.create_rectangle(x,y,x + Tamaño_objetos, y + Tamaño_objetos, fill=Color_Serpiente, tag="serpiente")
            self.cuadrados.append(cuadrado)

class Comida:
    def __init__(self):
        
        #generamos la comida en uno de los lugares de la pantalla
        x = random.randint(0, (Bloques)-1) * Tamaño_objetos
        y = (random.randint(0, (Bloques)-1) * Tamaño_objetos)

        self.coordenadas = [x, y]
        Lienzo.create_oval(x,y, x+Tamaño_objetos, y+Tamaño_objetos, fill=Color_Comida, tag="comida")

def calcular_lado_base():
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()
    return int(min(ancho_pantalla, alto_pantalla) * 0.7)

def centrar_ventana(ventana):
    ventana.update_idletasks()

    ancho = ventana.winfo_width()
    alto = ventana.winfo_height()

    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()

    x = (ancho_pantalla // 2) - (ancho // 2)
    y = (alto_pantalla // 2) - (alto // 2)

    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

def sig_turno(serpiente, comida):

    global juego_activo,nivel_actual,Puntuacion, frutas_comidas

    if not juego_activo or not ventana.winfo_exists():
        return
    
    x, y = serpiente.coordenadas[0]

    movimientos = {
        "arriba": (0, -Tamaño_objetos),
        "abajo": (0, Tamaño_objetos),
        "izquierda": (-Tamaño_objetos, 0),
        "derecha": (Tamaño_objetos, 0)
    }

    dx, dy = movimientos[Direccion]
    x += dx
    y += dy

    serpiente.coordenadas.insert(0, [x,y])
    cuadrado = Lienzo.create_rectangle(x,y, x+Tamaño_objetos, y+Tamaño_objetos, fill=Color_Serpiente)
    serpiente.cuadrados.insert(0,cuadrado)

    if x == comida.coordenadas[0] and y == comida.coordenadas[1]:
        Puntuacion+=1
        frutas_comidas += 1
        if modo_historia and frutas_comidas >= meta_frutas:
            pasar_siguiente_nivel()
        Lienzo.delete("comida")
        comida = Comida()

    else:
        del serpiente.coordenadas[-1]
        Lienzo.delete(serpiente.cuadrados[-1])
        del serpiente.cuadrados[-1]

    if colisiones(serpiente):
        fin_del_juego()
        return

    if Marcador.winfo_exists():
        if modo_historia:
            if nivel_dificultad < len(niveles_historia):
                Marcador.config(
                    text=f"Nvl: {nivel_actual + 1}  - {niveles_historia[nivel_dificultad]}    Manzanas:{frutas_comidas}"
                )
        else:
            Marcador.config(text=f"Puntuación: {Puntuacion}")
    if juego_activo and ventana.winfo_exists():
        ventana.after(Velocidad, sig_turno, serpiente, comida)

def pasar_siguiente_nivel():
    global nivel_actual, nivel_dificultad,juego_activo, nivel_mapa

    juego_activo = False
    nivel_actual += 1
    nivel_mapa += 1

    if nivel_actual >= 3:
        nivel_actual = 0
        nivel_dificultad += 1
        nivel_mapa = 0
    
    ventana_nivel = Toplevel(ventana)
    ventana_nivel.title("NIVEL SUPERADO")
    ventana_nivel.geometry("500x250")
    ventana_nivel.config(bg="#258545")
    ventana_nivel.resizable(False, False)

    Label(ventana_nivel,
          text="¡Nivel Completado!",
          font=("Times New Roman", 30),
          fg="#E9C10F",
          bg="#258545"
          ).pack(pady=20)

    Button(ventana_nivel,
            text="Siguiente Nivel",
            font=("Times New Roman", 30),
            bg="#77F777",
            fg="#853B25",
            activebackground="black",
            activeforeground="#7D917A",
            bd=0,
            highlightthickness=5,
            command=lambda: [ventana_nivel.destroy(), cargar_nivel_historia()]
           ).pack(pady=50)
    centrar_ventana(ventana_nivel)

def camb_direccion(nueva_direccion):
    global Direccion

    #Evitamos que se generen giros de 180 grados
    opuestos = {
        "izquierda": "derecha",
        "derecha": "izquierda",
        "arriba": "abajo",
        "abajo": "arriba"
    }
    #Si la dirección guardada
    if Direccion != opuestos[nueva_direccion]:
        Direccion = nueva_direccion

def colisiones(serpiente):
    x, y = serpiente.coordenadas[0] #Posición de la cabeza de la serpiente
    if not (0 <= x < Tamaño_objetos*Bloques and 0 <= y < Tamaño_objetos*Bloques):
        return True

    for partes_cuerpo in serpiente.coordenadas[1:]:#Comprobamos esto para todas las partes del cuerpo de la serpiente
        if x == partes_cuerpo[0] and y == partes_cuerpo[1]:
            
            return True
    return False

def fin_del_juego():

    #Lienzo.delete(ALL)
    Lienzo.create_text(
        Lienzo.winfo_width()/2, 
        Lienzo.winfo_height()/2,
        font=('Times New Roman',50), 
        text="FIN DEL JUEGO", 
        fill="red", 
        tag="FIN_DEL_JUEGO"
    )

    respuesta = messagebox.askyesno(
        "Juego Terminado",
        "¿Deseas iniciar un nuevo juego?"
    )

    if respuesta:
        for widget in ventana.winfo_children():
            widget.destroy()
        menu_configuracion()
    else:
        ventana.destroy()

def mostrar_final_historia():
    global modo_historia

    ventana_final = Toplevel(ventana)
    centrar_ventana(ventana_final)
    ventana_final.title("¡Felicidades!")
    ventana_final.geometry("500x250")
    ventana_final.config(bg="#258570")
    ventana_final.resizable(False, False)
    
    Label(ventana_final,
          text="🎉 ¡Felicidades!\nHas completado el Modo Historia 🎉",
          font=("Times New Roman", 25),
          fg="#06AC45",
          bg="#258570"
          ).pack(pady=20)

    Button(ventana_final,
           text="Volver al Menú",
           font=("Times New Roman", 20),
           bg="#77F777",
           fg="#853B25",
           activebackground="black",
           activeforeground="#7D917A",
           command=lambda: [ventana_final.destroy(), menu_configuracion()]
           ).pack(pady=20)
    modo_historia=False

def crear_juego():
    global ventana, Lienzo, Tamaño_objetos
    global Ancho_juego, Altura_juego
    global Puntuacion, Direccion, Marcador
    global Bloques, Velocidad, dif_var, mapa_var

    Bloques = tamaños[mapa_var.get()]
    Velocidad = dificultades[dif_var.get()]

    for ventanas in configuraciones.winfo_children():
        ventanas.destroy()

    ventana = configuraciones
    ventana.title("JUEGO DE LA SERPIENTE")
    ventana.config(bg="green")
    ventana.resizable(False,False)
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()

    lado_base = int(min(ancho_pantalla, alto_pantalla) * 0.65) 
    lado_base -=lado_base%Bloques
    Tamaño_objetos = lado_base // Bloques
    print(Tamaño_objetos)
    
    Ancho_juego = Tamaño_objetos * Bloques
    Altura_juego = Ancho_juego
    print(Ancho_juego)
    print(Altura_juego)
    
    Puntuacion = 0
    Direccion = 'abajo'
    if modo_historia:
        Marcador = Label(ventana, text = f"Nvl: {nivel_actual+1}    {dif_var.get()}    {frutas_comidas+1}", 
                         font=('Times New Roman', 30, 'bold'),
                         bg="#77F777",
                         )
    else:
        Marcador = Label(ventana, text = f"Puntuación: {Puntuacion}", 
                         font=('Times New Roman', 30, 'bold'),
                         bg="#77F777",
                        )
    Marcador.pack()

    Lienzo = Canvas(ventana, bg=Color_Fondo, height= Altura_juego, width= Ancho_juego)
    Lienzo.pack()

    ruta_imagen = os.path.join(os.path.dirname(__file__), "fondo_juego.png")
    fondo_img = PhotoImage(file=ruta_imagen)
    Lienzo.create_image(0, 0, image=fondo_img, anchor="nw")
    Lienzo.image = fondo_img

    centrar_ventana(ventana)

    ventana.bind('<Left>', lambda event: camb_direccion('izquierda'))
    ventana.bind('<Right>', lambda event: camb_direccion('derecha'))
    ventana.bind('<Up>', lambda event: camb_direccion('arriba'))
    ventana.bind('<Down>', lambda event: camb_direccion('abajo'))


    serpiente = Serpiente()
    comida = Comida()
    sig_turno(serpiente,comida)

def cargar_nivel_historia():
    global nivel_actual,nivel_dificultad,frutas_comidas, dif_var, mapa_var,juego_activo

    if nivel_dificultad >= len(niveles_historia):
        mostrar_final_historia()
        return

    frutas_comidas = 0
    juego_activo = True

    dif_var.set(niveles_historia[nivel_dificultad])
    mapa_var.set(niveles_mapa[nivel_mapa])
    crear_juego()

def iniciar_modo_historia():
    global modo_historia, nivel_actual, frutas_comidas, nivel_dificultad, nivel_mapa

    modo_historia = True
    nivel_actual = 0
    frutas_comidas = 0
    nivel_dificultad = 0
    nivel_mapa = 0

    ventana_nivel = Toplevel(ventana)
    ventana_nivel.title("Explicación modo historia")
    ventana_nivel.geometry("500x250")
    ventana_nivel.config(bg="#258545")
    ventana_nivel.resizable(False, False)

    Label(ventana_nivel,
          text="\nEn el modo historia, debes pasar por 9 niveles,\n "+
          "donde tanto la velocidad y el tamaño del mapa son variantes,\n"+
          "por cada nivel debes comer 5 manzanas\n Para pasar al siguiente, \n¡BUENA SUERTE!",
          font=("Times New Roman", 15),
          fg="#E9C10F",
          bg="#258545"
          ).pack(pady=1)

    Button(ventana_nivel,
            text="EMPEZAR!!",
            font=("Times New Roman", 30),
            bg="#77F777",
            fg="#853B25",
            activebackground="black",
            activeforeground="#7D917A",
            bd=0,
            highlightthickness=5,
            command=lambda: [ventana_nivel.destroy(), cargar_nivel_historia()]
           ).pack(pady=20)
    centrar_ventana(ventana_nivel)
    
    #cargar_nivel_historia()

def menu_configuracion():
    global configuraciones, dificultades, tamaños, dif_var, mapa_var
    
    configuraciones = ventana
    configuraciones.withdraw()
    configuraciones.title("JUEGO DE LA SERPIENTE")
    configuraciones.resizable(False, False)

    for widget in configuraciones.winfo_children():
        widget.destroy()

    canvas = Canvas(configuraciones, highlightthickness=0)
    canvas.place(relwidth=1, relheight=1)
    
    ruta_imagen = os.path.join(os.path.dirname(__file__), "fondo_pantalla.png")
    fondo_img = PhotoImage(file=ruta_imagen)
    canvas.create_image(0, 0, image=fondo_img, anchor="nw")

    canvas.image = fondo_img

    lado_base = calcular_lado_base()
    ventana.geometry(f"{lado_base}x{lado_base}")

    tam_titulo = int(lado_base * 0.045)
    tam_portada= int(lado_base * 0.05)
    tam_opciones = int(lado_base * 0.035)
    tam_boton = int(lado_base * 0.04)

    dificultades = {
        "Fácil": 120,
        "Normal": 60,
        "Difícil": 35
    }

    tamaños = {
        "15 x 15": 15,
        "20 x 20": 20,
        "30 x 30": 30
    }

    dif_var = StringVar(value="Normal")
    mapa_var = StringVar(value="20 x 20")

    centro_x = lado_base / 2
    pos_y = lado_base * 0.2
    espacio = lado_base * 0.1

    Portada = Label(canvas,
                    text="JUEGO DE LA SEPIENTE",
                    font=("Times New Roman", tam_portada),
                    bg="black",
                    fg="#106E20")
    canvas.create_window(centro_x, pos_y/2, window=Portada)

    titulo1 = Label(canvas,
                    text="Selecciona Dificultad",
                    font=("Times New Roman", tam_titulo),
                    bg="black",
                    fg="#7D917A")

    canvas.create_window(centro_x, pos_y , window=titulo1)

    menu_dificultad = OptionMenu(canvas, dif_var, *dificultades.keys())
    menu_dificultad.config(
        font=("Times New Roman", tam_opciones),
        bg="black",
        fg="#28641E",
        activebackground="black",
        activeforeground="#7D917A",
        highlightthickness=1,
        bd=0
    )
    menu = menu_dificultad["menu"]
    menu.config(
        font=("Times New Roman", tam_opciones),
        bg="#DAF5D5",
        fg="#28641E",
        activebackground="#1f1f1f",
        activeforeground="#7D917A"
    )
    canvas.create_window(centro_x, pos_y + espacio, window=menu_dificultad)

    titulo2 = Label(canvas,
                    text="Selecciona Tamaño del Mapa",
                    font=("Times New Roman", tam_titulo),
                    bg="black",
                    fg="#7D917A")

    canvas.create_window(centro_x, pos_y + espacio*2, window=titulo2)

    menu_mapa = OptionMenu(canvas, mapa_var, *tamaños.keys())
    menu_mapa.config(
        font=("Times New Roman", tam_opciones),
        bg="black",
        fg="#28641E",
        activebackground="black",
        activeforeground="#7D917A",
        highlightthickness=1,
        bd=0
    )
    menu = menu_mapa["menu"]
    menu.config(
        font=("Times New Roman", tam_opciones),
        bg="#DAF5D5",
        fg="#28641E",
        activebackground="#ECE1E1",
        activeforeground="#7D917A"
    )
    canvas.create_window(centro_x, pos_y + espacio*3, window=menu_mapa)

    btn_iniciar = Button(canvas,
                        text="Modo Clásico",
                        font=("Times New Roman", tam_boton, "bold"),
                        bg="#164E29",
                        fg="#258545",
                        command=crear_juego)
    btn_historia = Button(canvas,
                      text="Modo Historia",
                      font=("Times New Roman", tam_boton, "bold"),
                      bg="#A13D0F",
                      fg="#10A523",
                      command=iniciar_modo_historia)

    canvas.create_window(centro_x, pos_y + espacio*4, window=btn_iniciar)

    canvas.create_window(centro_x, pos_y + espacio*5.5, window=btn_historia)
    
    centrar_ventana(configuraciones)

    configuraciones.deiconify()

ventana = Tk()
menu_configuracion()
ventana.mainloop()