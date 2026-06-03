# 15.2.py
import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime

class SteamApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steam - Статус пользователя")
        self.root.geometry("450x400")
        
        self.api_key = "CBB3CB33919B8917BCEA2A1D42755808"
        
        tk.Label(root, text="Введите Steam ID или Vanity URL:", font=("Arial", 10)).pack(pady=10)
        tk.Label(root, text="(пример: 76561197960435530 или короткое имя)", font=("Arial", 8), fg="gray").pack()
        
        self.user_entry = tk.Entry(root, width=35)
        self.user_entry.pack(pady=5)
        
        tk.Button(root, text="Получить информацию", command=self.get_user_info, bg="#1b2838", fg="white").pack(pady=10)
        
        self.result_text = tk.Text(root, height=12, width=50, wrap=tk.WORD)
        self.result_text.pack(pady=10, padx=10)
        
        self.personastates = {
            0: "Оффлайн",
            1: "Онлайн",
            2: "Занят",
            3: "В отъезде",
            4: "Сплю",
            5: "Хочет поиграть",
            6: "Хочет поиграть"
        }
        
        self.visibility_states = {
            1: "Приватный",
            2: "Только друзьям",
            3: "Публичный"
        }
    
    def resolve_vanity_url(self, vanity_url):
        try:
            url = f"https://api.steampowered.com/ISteamUser/ResolveVanityURL/v0001/?key={self.api_key}&vanityurl={vanity_url}"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data['response']['success'] == 1:
                return data['response']['steamid']
            else:
                return None
        except Exception as e:
            print(f"Ошибка ResolveVanityURL: {e}")
            return None
    
    def get_user_info(self):
        user_input = self.user_entry.get().strip()
        if not user_input:
            messagebox.showwarning("Ошибка", "Введите Steam ID или короткое имя")
            return
        
        steam_id = user_input
        
        if not user_input.isdigit() and not user_input.startswith("765"):
            resolved_id = self.resolve_vanity_url(user_input)
            if resolved_id:
                steam_id = resolved_id
            else:
                messagebox.showerror("Ошибка", "Не удалось найти пользователя по короткому имени")
                return
        
        try:
            url = f"https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v0002/?key={self.api_key}&steamids={steam_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                messagebox.showerror("Ошибка", f"HTTP ошибка: {response.status_code}")
                return
            
            data = response.json()
            
            self.result_text.delete(1.0, tk.END)
            
            if data['response']['players']:
                player = data['response']['players'][0]
                
                name = player.get('personaname', 'Неизвестно')
                status = self.personastates.get(player.get('personastate', 0), 'Неизвестно')
                
                game = player.get('gameextrainfo', '')
                if not game:
                    game = "Не играет"
                
                last_logoff = player.get('lastlogoff', 0)
                if last_logoff:
                    last_online = datetime.fromtimestamp(last_logoff).strftime('%Y-%m-%d %H:%M:%S')
                else:
                    last_online = 'Неизвестно'
                
                community_visibility = player.get('communityvisibilitystate', 1)
                visibility = self.visibility_states.get(community_visibility, "Неизвестно")
                
                if community_visibility == 1:
                    self.result_text.insert(tk.END, "ПРОФИЛЬ ПРИВАТНЫЙ\n")
                    self.result_text.insert(tk.END, "Невозможно получить дополнительную информацию\n")
                    self.result_text.insert(tk.END, f"Steam ID: {steam_id}\n")
                    self.result_text.insert(tk.END, f"Приватность: {visibility}\n")
                    return
                
                result = f"ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ:\n"
                result += f"{'='*40}\n"
                result += f"Steam ID: {steam_id}\n"
                result += f"Имя: {name}\n"
                result += f"Статус: {status}\n"
                result += f"Игра: {game}\n"
                result += f"Последний онлайн: {last_online}\n"
                result += f"Приватность: {visibility}\n"
                
                profile_url = f"https://steamcommunity.com/profiles/{steam_id}/"
                result += f"\nСсылка на профиль:\n{profile_url}\n"
                
                avatar = player.get('avatarmedium', '')
                if avatar:
                    result += f"\nАватар: {avatar}"
                
                self.result_text.insert(tk.END, result)
            else:
                self.result_text.insert(tk.END, "Пользователь не найден\n")
                self.result_text.insert(tk.END, "Возможные причины:\n")
                self.result_text.insert(tk.END, "1. Неверный Steam ID\n")
                self.result_text.insert(tk.END, "2. Профиль полностью скрыт\n")
                self.result_text.insert(tk.END, "3. Неверный API ключ\n")
                self.result_text.insert(tk.END, f"\nSteam ID который вы ввели: {steam_id}")
                
        except requests.exceptions.Timeout:
            messagebox.showerror("Ошибка", "Превышено время ожидания. Проверьте соединение с интернетом")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка", f"Ошибка сети: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить данные: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SteamApp(root)
    root.mainloop()
