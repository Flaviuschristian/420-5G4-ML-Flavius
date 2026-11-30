import sys
from pathlib import Path

import customtkinter as ctk

APP_DIR = Path(__file__).resolve().parent
BUILD_DIR = APP_DIR.parent / "build"
DATA_DIR = APP_DIR.parent / "data"
BOOKS_FILE = DATA_DIR / "books.txt"
USERS_FILE = DATA_DIR / "users.txt"

sys.path.insert(0, str(BUILD_DIR))

try:
    import bibliotheque_py as bp
except ImportError as exc:
    bp = None
    IMPORT_ERROR = exc
else:
    IMPORT_ERROR = None


class LibraryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bibliothèque")
        self.geometry("900x680")
        self.minsize(760, 560)

        self.filemanager = None
        self.library = None
        self._build_layout()
        self._init_library()

    def _build_layout(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(14, 6))
        ctk.CTkLabel(
            header,
            text="Bibliothèque",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(side="left")
        self.stats_label = ctk.CTkLabel(header, text="")
        self.stats_label.pack(side="right")

        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=6)
        self.tabs.add("Livres")
        self.tabs.add("Utilisateurs")

        self._build_books_tab()
        self._build_users_tab()

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=(0, 14))
        ctk.CTkButton(footer, text="Sauvegarder", command=self.save_data).pack(
            side="left"
        )
        ctk.CTkButton(
            footer, text="Recharger", command=self.reload_data, fg_color="gray40"
        ).pack(side="left", padx=8)
        self.status_label = ctk.CTkLabel(footer, text="Prêt")
        self.status_label.pack(side="right")

    def _build_books_tab(self):
        tab = self.tabs.tab("Livres")

        form = ctk.CTkFrame(tab)
        form.pack(fill="x", padx=4, pady=(4, 8))
        self.book_title = ctk.CTkEntry(form, placeholder_text="Titre")
        self.book_author = ctk.CTkEntry(form, placeholder_text="Auteur")
        self.book_isbn = ctk.CTkEntry(form, placeholder_text="ISBN")
        self.book_title.grid(row=0, column=0, padx=6, pady=8, sticky="ew")
        self.book_author.grid(row=0, column=1, padx=6, pady=8, sticky="ew")
        self.book_isbn.grid(row=0, column=2, padx=6, pady=8, sticky="ew")
        form.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkButton(
            form, text="Ajouter un livre", command=self.add_book, width=140
        ).grid(row=0, column=3, padx=6, pady=8)

        tools = ctk.CTkFrame(tab, fg_color="transparent")
        tools.pack(fill="x", padx=4, pady=(0, 8))
        self.search_entry = ctk.CTkEntry(
            tools, placeholder_text="Rechercher par titre ou auteur"
        )
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda _event: self.refresh_books())
        ctk.CTkButton(tools, text="Rechercher", command=self.refresh_books, width=100).pack(
            side="left", padx=8
        )
        ctk.CTkButton(
            tools, text="Tout afficher", command=self.clear_search, width=100
        ).pack(side="left")
        self.borrower_entry = ctk.CTkEntry(
            tools, placeholder_text="ID utilisateur", width=160
        )
        self.borrower_entry.pack(side="left", padx=(8, 0))

        self.books_list = ctk.CTkScrollableFrame(tab, label_text="Livres")
        self.books_list.pack(fill="both", expand=True, padx=4, pady=4)

    def _build_users_tab(self):
        tab = self.tabs.tab("Utilisateurs")

        form = ctk.CTkFrame(tab)
        form.pack(fill="x", padx=4, pady=(4, 8))
        self.user_name = ctk.CTkEntry(form, placeholder_text="Nom")
        self.user_id = ctk.CTkEntry(form, placeholder_text="ID utilisateur")
        self.user_name.grid(row=0, column=0, padx=6, pady=8, sticky="ew")
        self.user_id.grid(row=0, column=1, padx=6, pady=8, sticky="ew")
        form.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(
            form, text="Ajouter un utilisateur", command=self.add_user, width=160
        ).grid(row=0, column=2, padx=6, pady=8)

        self.users_list = ctk.CTkScrollableFrame(tab, label_text="Utilisateurs")
        self.users_list.pack(fill="both", expand=True, padx=4, pady=4)

    def _init_library(self):
        if bp is None:
            self._set_status(f"Module bibliotheque_py introuvable : {IMPORT_ERROR}")
            return
        self.filemanager = bp.FileManager(str(BOOKS_FILE), str(USERS_FILE))
        self.reload_data()

    def _set_status(self, text):
        self.status_label.configure(text=text)

    def _clear(self, frame):
        for child in frame.winfo_children():
            child.destroy()

    def reload_data(self):
        if bp is None:
            return
        self.library = bp.Library()
        try:
            if self.filemanager.fileExists(str(BOOKS_FILE)) and self.filemanager.fileExists(
                str(USERS_FILE)
            ):
                self.filemanager.loadLibraryData(self.library)
                self._set_status("Données chargées")
            else:
                self._set_status("Fichiers de données absents, bibliothèque vide")
        except Exception as exc:
            self._set_status(f"Erreur de chargement : {exc}")
        self.refresh_all()

    def save_data(self):
        if bp is None:
            return
        try:
            ok = self.filemanager.saveLibraryData(self.library)
            self._set_status("Sauvegarde effectuée" if ok else "Échec de la sauvegarde")
        except Exception as exc:
            self._set_status(f"Erreur de sauvegarde : {exc}")

    def refresh_all(self):
        self.refresh_books()
        self.refresh_users()
        self._update_stats()

    def _update_stats(self):
        if self.library is None:
            self.stats_label.configure(text="")
            return
        self.stats_label.configure(
            text=(
                f"{self.library.getTotalBooks()} livres · "
                f"{self.library.getAvailableBookCount()} disponibles · "
                f"{self.library.getCheckedOutBookCount()} empruntés"
            )
        )

    def clear_search(self):
        self.search_entry.delete(0, "end")
        self.refresh_books()

    def refresh_books(self):
        if self.library is None:
            return
        self._clear(self.books_list)
        query = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        try:
            if query:
                books = list(self.library.searchBooksByTitle(query))
                author_books = list(self.library.searchBooksByAuthor(query))
                seen = set()
                combined = []
                for book in books + author_books:
                    isbn = book.getISBN()
                    if isbn not in seen:
                        seen.add(isbn)
                        combined.append(book)
                books = combined
            else:
                books = list(self.library.getAllBooks())
        except Exception as exc:
            self._set_status(f"Erreur d'affichage : {exc}")
            return

        if not books:
            ctk.CTkLabel(self.books_list, text="Aucun livre").pack(pady=12)
            return

        for book in books:
            title = book.getTitle()
            author = book.getAuthor()
            isbn = book.getISBN()
            available = book.getAvailability()
            borrower = book.getBorrowerId()
            status = "Disponible" if available else f"Emprunté ({borrower})"

            row = ctk.CTkFrame(self.books_list)
            row.pack(fill="x", pady=3, padx=2)
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                row,
                text=f"{title} — {author}",
                anchor="w",
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=0, sticky="w", padx=8, pady=(6, 0))
            ctk.CTkLabel(
                row, text=f"ISBN {isbn} · {status}", anchor="w"
            ).grid(row=1, column=0, sticky="w", padx=8, pady=(0, 6))

            if available:
                ctk.CTkButton(
                    row,
                    text="Emprunter",
                    width=100,
                    command=lambda i=isbn: self.borrow_book(i),
                ).grid(row=0, column=1, rowspan=2, padx=8)
            else:
                ctk.CTkButton(
                    row,
                    text="Retourner",
                    width=100,
                    command=lambda i=isbn: self.return_book(i),
                ).grid(row=0, column=1, rowspan=2, padx=8)

    def refresh_users(self):
        if self.library is None:
            return
        self._clear(self.users_list)
        try:
            users = list(self.library.getAllUsers())
        except Exception as exc:
            self._set_status(f"Erreur d'affichage : {exc}")
            return

        if not users:
            ctk.CTkLabel(self.users_list, text="Aucun utilisateur").pack(pady=12)
            return

        for user in users:
            name = user.getName()
            user_id = user.getUserId()
            borrowed = list(user.getBorrowedBooks())
            detail = ", ".join(borrowed) if borrowed else "Aucun emprunt"

            row = ctk.CTkFrame(self.users_list)
            row.pack(fill="x", pady=3, padx=2)
            ctk.CTkLabel(
                row,
                text=f"{name} — {user_id}",
                anchor="w",
                font=ctk.CTkFont(weight="bold"),
            ).pack(fill="x", padx=8, pady=(6, 0))
            ctk.CTkLabel(row, text=detail, anchor="w").pack(
                fill="x", padx=8, pady=(0, 6)
            )

    def add_book(self):
        if self.library is None:
            return
        title = self.book_title.get().strip()
        author = self.book_author.get().strip()
        isbn = self.book_isbn.get().strip()
        if not title or not author or not isbn:
            self._set_status("Titre, auteur et ISBN sont obligatoires")
            return
        if self.library.findBookByISBN(isbn) is not None:
            self._set_status("Un livre avec cet ISBN existe déjà")
            return
        try:
            self.library.addBook(bp.Book(title, author, isbn))
        except Exception as exc:
            self._set_status(f"Erreur d'ajout : {exc}")
            return
        self.book_title.delete(0, "end")
        self.book_author.delete(0, "end")
        self.book_isbn.delete(0, "end")
        self._set_status(f"Livre ajouté : {title}")
        self.refresh_all()

    def add_user(self):
        if self.library is None:
            return
        name = self.user_name.get().strip()
        user_id = self.user_id.get().strip()
        if not name or not user_id:
            self._set_status("Nom et ID utilisateur sont obligatoires")
            return
        if self.library.findUserById(user_id) is not None:
            self._set_status("Un utilisateur avec cet ID existe déjà")
            return
        try:
            self.library.addUser(bp.User(name, user_id))
        except Exception as exc:
            self._set_status(f"Erreur d'ajout : {exc}")
            return
        self.user_name.delete(0, "end")
        self.user_id.delete(0, "end")
        self._set_status(f"Utilisateur ajouté : {name}")
        self.refresh_all()

    def borrow_book(self, isbn):
        if self.library is None:
            return
        user_id = self.borrower_entry.get().strip()
        if not user_id:
            self._set_status("Saisir l'ID utilisateur avant d'emprunter")
            return
        try:
            ok = self.library.checkOutBook(isbn, user_id)
        except Exception as exc:
            self._set_status(f"Erreur d'emprunt : {exc}")
            return
        self._set_status("Emprunt enregistré" if ok else "Emprunt impossible")
        self.refresh_all()

    def return_book(self, isbn):
        if self.library is None:
            return
        try:
            ok = self.library.returnBook(isbn)
        except Exception as exc:
            self._set_status(f"Erreur de retour : {exc}")
            return
        self._set_status("Retour enregistré" if ok else "Retour impossible")
        self.refresh_all()


def main():
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    app = LibraryApp()
    if bp is None:
        app._set_status(f"Module bibliotheque_py introuvable : {IMPORT_ERROR}")
    app.mainloop()


if __name__ == "__main__":
    main()
