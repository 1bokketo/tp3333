import json
import tkinter as tk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt

# ===== МОДЕЛЬ =====
class PopulationData:
    def __init__(self, year, population):
        self.year = year
        self.population = population


# ===== ЗАГРУЗКА =====
def load_data(path):
    with open(path, 'r', encoding='utf-8') as f:
        raw = json.load(f)
    return [PopulationData(item["Year"], item["Population"]) for item in raw]


# ===== АНАЛИЗ =====
def analyze(data):
    max_growth = float('-inf')
    max_decline = float('inf')
    growth_year = 0
    decline_year = 0

    for i in range(1, len(data)):
        change = ((data[i].population - data[i-1].population) / data[i-1].population) * 100

        if change > max_growth:
            max_growth = change
            growth_year = data[i].year

        if change < max_decline:
            max_decline = change
            decline_year = data[i].year

    return max_growth, growth_year, max_decline, decline_year


# ===== СКОЛЬЗЯЩАЯ СРЕДНЯЯ =====
def moving_average(data, n, years):
    result = data.copy()

    for _ in range(years):
        last_values = result[-n:]
        avg = sum(x.population for x in last_values) / n

        result.append(PopulationData(result[-1].year + 1, avg))

    return result


# ===== GUI =====
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Анализ населения")

        self.data = []

        tk.Button(root, text="Открыть файл", command=self.open_file).pack()

        self.result_label = tk.Label(root, text="")
        self.result_label.pack()

        tk.Label(root, text="n (скользящая средняя):").pack()
        self.n_entry = tk.Entry(root)
        self.n_entry.pack()

        tk.Label(root, text="Прогноз (лет):").pack()
        self.years_entry = tk.Entry(root)
        self.years_entry.pack()

        tk.Button(root, text="Построить график", command=self.plot).pack()

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if not path:
            return

        self.data = load_data(path)

        res = analyze(self.data)

        self.result_label.config(
            text=f"Макс рост: {res[0]:.2f}% ({res[1]})\n"
                 f"Макс падение: {res[2]:.2f}% ({res[3]})"
        )

    def plot(self):
        if not self.data:
            messagebox.showerror("Ошибка", "Сначала загрузи файл")
            return

        try:
            n = int(self.n_entry.get())
            years = int(self.years_entry.get())
        except:
            messagebox.showerror("Ошибка", "Введите числа")
            return

        forecast = moving_average(self.data, n, years)

        # исходные данные
        x = [d.year for d in self.data]
        y = [d.population for d in self.data]

        # прогноз
        fx = [d.year for d in forecast]
        fy = [d.population for d in forecast]

        plt.figure()
        plt.plot(x, y, label="Реальные данные")
        plt.plot(fx, fy, linestyle="--", label="Прогноз")

        plt.xlabel("Год")
        plt.ylabel("Население")
        plt.title("Численность населения + прогноз")
        plt.legend()
        plt.grid()

        plt.show()


# ===== ЗАПУСК =====
root = tk.Tk()
app = App(root)
root.mainloop()