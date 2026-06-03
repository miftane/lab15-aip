# 15.2.py
import tkinter as tk
from tkinter import messagebox
import requests

class SteamApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steam - Статус пользователя")
        self.root.geometry("400x300")
        
        self.api_key = "CBB3CB33919B8917BCEA2A1D42755808"  # Замените на свой ключ
        
        # Интерфейс
        tk.Label(root, text="Введите Steam ID или Vanity URL:", font=("Arial", 10)).pack(pady=10)
        tk.Label(root, text="(пример: STEAM_0:0:12345678 или короткое имя)", font=("Arial", 8), fg="gray").pack()
        
        self.user_entry = tk.Entry(root, width=30)
        self.user_entry.pack(pady=5)
        
        tk.Button(root, text="Получить информацию", command=self.get_user_info, bg="#1b2838", fg="white").pack(pady=10)
        
        self.result_label = tk.Label(root, text="", font=("Arial", 10), justify=tk.LEFT)
        self.result_label.pack(pady=10)
        
        # Статусы онлайна Steam
        self.personastates = {
            0: "Оффлайн",
            1: "Онлайн",
            2: "Занят",
            3: "В отъезде",
            4: "Сплю",
            5: "Хочет поиграть",
            6: "Хочет поиграть"
        }
    
    def resolve_vanity_url(self, vanity_url):
        """Преобразует короткое имя в Steam ID"""
        try:
            url = f"http://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/?key={self.api_key}&vanityurl={vanity_url}"
            response = requests.get(url)
            data = response.json()
            
            if data['response']['success'] == 1:
                return data['response']['steamid']
            else:
                return None
        except:
            return None
    
    def get_user_info(self):
        user_input = self.user_entry.get().strip()
        if not user_input:
            messagebox.showwarning("Ошибка", "Введите Steam ID или короткое имя")
            return
        
        steam_id = user_input
        
        # Если введено короткое имя (не начинается с STEAM_ и не содержит чисел с подчеркиванием)
        if not (user_input.startswith("STEAM_") or user_input.isdigit()):
            resolved_id = self.resolve_vanity_url(user_input)
            if resolved_id:
                steam_id = resolved_id
            else:
                messagebox.showerror("Ошибка", "Не удалось найти пользователя")
                return
        
        try:
            # Получаем информацию о пользователе
            url = f"http://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/?key={self.api_key}&steamids={steam_id}"
            response = requests.get(url)
            data = response.json()
            
            if response.status_code == 200 and data['response']['players']:
                player = data['response']['players'][0]
                
                # Получаем информацию
                name = player.get('personaname', 'Неизвестно')
                status = self.personastates.get(player.get('personastate', 0), 'Неизвестно')
                
                # Текущая игра (если есть)
                game = player.get('gameextrainfo', 'Не играет')
                if game == 'Не играет':
                    game = player.get('gameid', 'Не играет')
                
                # Время последнего онлайна
                last_logoff = player.get('lastlogoff', 0)
                from datetime import datetime
                last_online = datetime.fromtimestamp(last_logoff).strftime('%Y-%m-%d %H:%M:%S') if last_logoff else 'Неизвестно'
                
                # Приватность профиля
                community_visibility = player.get('communityvisibilitystate', 1)
                visibility = "Публичный" if community_visibility == 3 else "Приватный"
                
                result = f"Steam ID: {steam_id}\n"
                result += f"Имя: {name}\n"
                result += f"Статус: {status}\n"
                result += f"Игра: {game}\n"
                result += f"Последний онлайн: {last_online}\n"
                result += f"Приватность: {visibility}\n"
                
                # Добавляем аватар (URL)
                avatar = player.get('avatarmedium', '')
                if avatar:
                    result += f"\nАватар: {avatar}"
                
                self.result_label.config(text=result)
            else:
                messagebox.showerror("Ошибка", "Пользователь не найден или профиль приватный")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить данные: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SteamApp(root)
    root.mainloop()
