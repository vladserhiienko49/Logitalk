from customtkinter import *
from PIL import Image 
import threading 
import socket

class LogitalkApp(CTk):
    def __init__(self):
        super().__init__()
        
        self.geometry("600x570") 
        self.minsize(500, 450)
        self.title("Logitalk")
        #gbcfnm gjhn
        self.SERVER_IP = '7.tcp.eu.ngrok.io'  
        self.SERVER_PORT = 29871 

        # Мережеві налаштування
        self.username = "Анонім"
        self.client_socket = None

        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)

        # Бокове меню налаштувань
        self.sidebar_frame = CTkFrame(self, width=160, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.sidebar_title = CTkLabel(self.sidebar_frame, text="Налаштування", font=("Arial", 14, "bold"))
        self.sidebar_title.grid(row=0, column=0, padx=10, pady=(20, 10))

        # Перемикач теми оформлення (Світла / Темна)
        self.theme_switch = CTkSwitch(self.sidebar_frame, text="Темна тема", command=self.toggle_theme)
        self.theme_switch.grid(row=1, column=0, padx=10, pady=10)
        self.theme_switch.select()

        self.main_chat_frame = CTkFrame(self, fg_color="transparent")
        self.main_chat_frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=0)
        self.main_chat_frame.grid_columnconfigure(0, weight=1)
        self.main_chat_frame.grid_columnconfigure(1, weight=0)
        self.main_chat_frame.grid_rowconfigure(2, weight=1)

        self.top_frame = CTkFrame(self.main_chat_frame, fg_color="transparent")
        self.top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=(15, 0))
        
        self.welcome_label = CTkLabel(self.top_frame, text="Ласкаво просимо в LOGITALK!", font=("Arial", 16, "bold"))
        self.welcome_label.pack(anchor="w")
        
        self.user_label = CTkLabel(self.top_frame, text="", font=("Arial", 13), text_color="blue")
        self.user_label.pack(anchor="w", pady=(2, 0))

        self.register_button = CTkButton(
            self.main_chat_frame, text="REGISTER", width=100, height=35, 
            font=("Arial", 12, "bold"), command=self.open_registration
        )
        self.register_button.grid(row=0, column=1, padx=0, pady=(15, 0), sticky="ne") 

        self.title_chat = CTkLabel(self.main_chat_frame, text="Чат", font=("Arial", 16, "bold"))
        self.title_chat.grid(row=1, column=0, columnspan=2, padx=5, pady=(15, 5), sticky="w")

        self.chat_bg = CTkTextbox(self.main_chat_frame, fg_color="gray25", corner_radius=15)
        self.chat_bg.grid(row=2, column=0, columnspan=2, padx=0, pady=5, sticky="nsew")
        self.chat_bg.configure(state="disabled")

        self.bottom_frame = CTkFrame(self.main_chat_frame, fg_color="transparent")
        self.bottom_frame.grid(row=3, column=0, columnspan=2, padx=0, pady=15, sticky="ew")
        self.bottom_frame.grid_columnconfigure(0, weight=1) 

        self.message_input = CTkEntry(self.bottom_frame, height=45, placeholder_text="Повідомлення...", corner_radius=20)
        self.message_input.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.send_button = CTkButton(self.bottom_frame, width=95, height=45, text="Надіслати", corner_radius=20, command=self.send_message)
        self.send_button.grid(row=0, column=1, sticky="e")

        # Фоновий запуск підключення до сервера
        self.connect_to_server()

    def open_registration(self):
        self.register_button.grid_forget()

        reg_window = CTkToplevel(self)
        reg_window.geometry("400x400") 
        reg_window.grid_columnconfigure(0, weight=1)
        
        title = CTkLabel(reg_window, text="Реєстрація", font=("Arial", 16, "bold"))
        title.grid(row=0, column=0, pady=10, sticky="ew") 

        label_name = CTkLabel(reg_window, text="Введіть своє ім'я:")
        label_name.grid(row=1, column=0, padx=30, pady=(10, 0), sticky="w")

        input_name = CTkEntry(reg_window, height=40, text_color="blue", corner_radius=30)
        input_name.grid(row=2, column=0, padx=30, pady=5, sticky="ew")
        
        label_surname = CTkLabel(reg_window, text="Введіть своє прізвище:")
        label_surname.grid(row=3, column=0, padx=30, pady=(15, 0), sticky="w")

        input_surname = CTkEntry(reg_window, height=40, text_color="blue", corner_radius=30)
        input_surname.grid(row=4, column=0, padx=30, pady=5, sticky="ew")
        
        def submit_registration():
            name = input_name.get()
            surname = input_surname.get()
            
            self.username = f"{name} {surname}".strip() or "Анонім"
            reg_window.destroy()
            
            self.user_label.configure(text=f"Користувач: {name} {surname}")
            
            welcome_window = CTkToplevel(self)
            welcome_window.geometry("350x150")
            
            welcome_text = f"Вітаю вас у LOGITALK\n{name} {surname}"
            welcome_label = CTkLabel(welcome_window, text=welcome_text, font=("Arial", 16, "bold"))
            welcome_label.pack(pady=40, expand=True, fill="both")

        submit_button = CTkButton(
            reg_window, width=150, height=50, corner_radius=10, 
            fg_color="blue", text="Підтвердити", command=submit_registration
        )
        submit_button.grid(row=5, column=0, padx=30, pady=25, sticky="w")

    def toggle_theme(self):
        # Функція перемикання теми інтерфейсу
        if self.theme_switch.get() == 1:
            set_appearance_mode("dark")
        else:
            set_appearance_mode("light")

    def connect_to_server(self):
        # Окремий потік для уникнення зависання вікна додатка
        threading.Thread(target=self._network_loop, daemon=True).start()

    def _network_loop(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # ВИПРАВЛЕНО: замість '127.0.0.1' та 12345 використовуємо змінні з ngrok
            self.client_socket.connect((self.SERVER_IP, self.SERVER_PORT))
            self.print_to_chat("Система: Підключено до сервера!\n")
            while True:
                msg = self.client_socket.recv(1024).decode('utf-8')
                if not msg: break
                self.print_to_chat(msg + "\n")
        except Exception as e:
            # Можна вивести точну помилку для діагностики: f"Система: Помилка: {e}\n"
            self.print_to_chat("Система: Сервер недоступний.\n")

    def send_message(self):
        text = self.message_input.get().strip()
        if text:
            # Очищення текстового поля entry одразу при натисканні кнопки
            self.message_input.delete(0, END) 
            
            if self.client_socket:
                full_msg = f"{self.username}: {text}"
                try:
                    self.client_socket.send(full_msg.encode('utf-8'))
                    self.print_to_chat(f"Ви: {text}\n")
                except:
                    self.print_to_chat("Система: Втрачено зв'язок.\n")
            else:
                self.print_to_chat(f"Ви (офлайн): {text}\n")

    def print_to_chat(self, text):
        self.chat_bg.configure(state="normal")
        self.chat_bg.insert(END, text)
        self.chat_bg.configure(state="disabled")
        self.chat_bg.see(END)

app = LogitalkApp()
app.mainloop()
