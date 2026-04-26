import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import requests
from io import BytesIO
import random

class PixelImage:
    def __init__(self, master):
        self.master = master
        self.master.title("Pixel Image")
        self.master.geometry("850x850")

        # Banco de imágenes
        self.image_urls = [
            "https://i.pinimg.com/736x/a2/e2/74/a2e2740bf038e6c69f89c91425c99744.jpg",
            "https://i.pinimg.com/736x/a2/5e/2f/a25e2fea472ce0dbc3de5a39da64a712.jpg",
            "https://i.pinimg.com/736x/39/8d/c5/398dc507c8a2dbcc30e0a52d891819a6.jpg",
            "https://i.pinimg.com/736x/8a/a6/7a/8aa67ad39d6d9b04ca6663d8b68e8ecf.jpg",
            "https://i.pinimg.com/736x/4b/11/07/4b1107e88dbc74dcb2b15e678c456986.jpg",
            "https://i.pinimg.com/736x/8d/9b/5c/8d9b5cfec6161f449804e9a0449835da.jpg",
            "https://i.pinimg.com/736x/dd/8e/22/dd8e2237134e094e64dd9af2df1a71ed.jpg",
            "https://i.pinimg.com/736x/44/5e/7a/445e7a2ee92aa0d9065cbf2528b55709.jpg"
        ]
        self.used_images = []  # Lista para almacenar imágenes usadas

        self.select_new_image()

        self.canvas = tk.Canvas(master, width=800, height=800)
        self.canvas.pack()

        self.timer_label = tk.Label(master, text="15", font=("Helvetica", 24))
        self.timer_label.pack(pady=10)
        self.seconds_left = 15
        self.timer_running = True

        self.rgb_text = tk.Text(master, height=2, width=50)
        self.rgb_text.pack(pady=10)

        self.pixel_size = 20
        self.grid_size = 40
        self.pixels = {}

        self.word_bank = ["La Ingenieria", "Informática", "es el Futuro"]
        random.shuffle(self.word_bank)
        self.ordered_words = ["La Ingenieria", "Informática", "es el Futuro"]
        self.used_words = []

        self.create_pixels()
        self.change_random_pixel()
        self.master.bind("<Button-1>", self.identify_pixel)
        self.update_timer()

    def select_new_image(self):
        remaining_images = [url for url in self.image_urls if url not in self.used_images]
        if not remaining_images:
            self.used_images.clear()  # Reinicia si todas las imágenes ya fueron usadas
            remaining_images = self.image_urls[:]
        self.url = random.choice(remaining_images)
        self.used_images.append(self.url)
        self.load_image()

    def load_image(self):
        response = requests.get(self.url)
        self.image = Image.open(BytesIO(response.content)).resize((800, 800))
        self.pixel_image = self.image.convert("RGB")

    def create_pixels(self):
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                x1 = i * self.pixel_size
                y1 = j * self.pixel_size
                x2 = x1 + self.pixel_size
                y2 = y1 + self.pixel_size
                color = "#{:02x}{:02x}{:02x}".format(*self.pixel_image.getpixel((i * (800//self.grid_size), j * (800//self.grid_size))))
                rect = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
                self.pixels[(i, j)] = rect

    def change_random_pixel(self):
        self.changed_pixel = (random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1))
        x1 = self.changed_pixel[0] * self.pixel_size
        y1 = self.changed_pixel[1] * self.pixel_size
        x2 = x1 + self.pixel_size
        y2 = y1 + self.pixel_size
        self.original_color = self.pixel_image.getpixel((self.changed_pixel[0] * (800//self.grid_size), self.changed_pixel[1] * (800//self.grid_size)))
        r, g, b = self.original_color
        channel_to_change = random.choice(["r", "g", "b"])
        
        if channel_to_change == "r":
            r = random.randint(0, 255)
        elif channel_to_change == "g":
            g = random.randint(0, 255)
        else:
            b = random.randint(0, 255)
        
        new_color = (r, g, b)
        self.new_color_rgb = new_color
        self.new_color_hex = "#{:02x}{:02x}{:02x}".format(*new_color)
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.new_color_hex, outline="")
        
        self.rgb_text.delete(1.0, tk.END)
        self.rgb_text.insert(tk.END, f"Original RGB: {self.original_color}\nNuevo RGB: {new_color}\n")

    def update_timer(self):
        if self.timer_running and self.seconds_left > 0:
            self.seconds_left -= 1
            self.timer_label.config(text=str(self.seconds_left))
            self.master.after(1000, self.update_timer)
        elif self.seconds_left == 0:
            self.show_changed_pixel()

    def show_changed_pixel(self):
        x1 = self.changed_pixel[0] * self.pixel_size
        y1 = self.changed_pixel[1] * self.pixel_size
        x2 = x1 + self.pixel_size
        y2 = y1 + self.pixel_size
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="red", outline="")
        messagebox.showinfo("Píxel Cambiado", f"RGB Original: {self.original_color}\nNuevo RGB: {self.new_color_rgb}")

    def identify_pixel(self, event):
        x = event.x // self.pixel_size
        y = event.y // self.pixel_size

        if (x, y) == self.changed_pixel:
            self.timer_running = False
            if len(self.word_bank) > 0:
                self.word = self.word_bank.pop(0)
                self.used_words.append(self.word)
                messagebox.showinfo("Felicidades", f"¡Has encontrado el píxel cambiado! La palabra es: {self.word}\n\n"
                                                   f"RGB Original: {self.original_color}\nNuevo RGB: {self.new_color_rgb}\n\n")
                self.reset_game()
            else:
                final_message = " ".join(self.ordered_words)
                messagebox.showinfo("¡Juego Completo!", f"¡Has completado todas las palabras! El mensaje final es: {final_message}")
                self.master.quit()
        else:
            messagebox.showerror("Intenta de nuevo", "Ese no es el píxel.")

    def reset_game(self):
        self.canvas.delete("all")
        self.rgb_text.delete(1.0, tk.END)
        self.select_new_image()
        self.create_pixels()
        self.change_random_pixel()
        self.seconds_left = 15
        self.timer_running = True
        self.update_timer()

def main():
    def start_game():
        root.destroy()
        game_root = tk.Tk()
        app = PixelImage(game_root)
        game_root.mainloop()

    root = tk.Tk()
    root.title("Inicio del Juego")
    root.geometry("500x230")
    root.configure(bg="black")

    image_url = "https://i.pinimg.com/736x/5e/b9/f8/5eb9f883785356976693b9e470456f2f.jpg"
    response = requests.get(image_url)
    img_data = Image.open(BytesIO(response.content))
    img_data = img_data.resize((100, 100), Image.Resampling.LANCZOS)
    img = ImageTk.PhotoImage(img_data)

    img_label = tk.Label(root, image=img, bg="black")
    img_label.image = img
    img_label.place(x=380, y=120)

    tk.Label(root, text="La criptografía", font=("Helvetica", 16), fg="white", bg="black").pack(pady=20)
    tk.Button(root, text="Iniciar Juego", command=start_game, font=("Helvetica", 14), fg="white", bg="black").pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    main()
