# 15.1.py
import tkinter as tk
from tkinter import messagebox
import requests

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Погода")
        self.root.geometry("300x250")
        
        self.api_key = "Сюды апи ключ!!!!!!!!!!!!" 
        
        tk.Label(root, text="Введите город:", font=("Arial", 12)).pack(pady=10)
        
        self.city_entry = tk.Entry(root, width=20)
        self.city_entry.pack(pady=5)
        
        tk.Button(root, text="Узнать погоду", command=self.get_weather).pack(pady=10)
        
        self.result_label = tk.Label(root, text="", font=("Arial", 10), justify=tk.LEFT)
        self.result_label.pack(pady=10)
    
    def get_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("Ошибка", "Введите название города")
            return
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}&units=metric&lang=ru"
            response = requests.get(url)
            data = response.json()
            
            if response.status_code == 200:
                temp = data['main']['temp']
                feels_like = data['main']['feels_like']
                description = data['weather'][0]['description']
                humidity = data['main']['humidity']
                
                result = f"Город: {city}\n"
                result += f"Температура: {temp}°C\n"
                result += f"Ощущается как: {feels_like}°C\n"
                result += f"Описание: {description}\n"
                result += f"Влажность: {humidity}%"
                
                self.result_label.config(text=result)
            else:
                messagebox.showerror("Ошибка", "Город не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить данные: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
