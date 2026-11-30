import customtkinter as ctk


def main():
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.title("Test CustomTkinter")
    app.geometry("420x260")

    label = ctk.CTkLabel(
        app,
        text="Bonjour depuis CustomTkinter !",
        font=ctk.CTkFont(size=18, weight="bold"),
    )
    label.pack(pady=(60, 20))

    button = ctk.CTkButton(app, text="Fermer", command=app.destroy)
    button.pack(pady=10)

    app.mainloop()


if __name__ == "__main__":
    main()
