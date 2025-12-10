import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PyPDF2 import PdfReader, PdfWriter
from PyPDF2.errors import PdfReadError


def protect_pdf(input_path: str, output_path: str, password: str) -> None:
    """Apply password protection to a PDF file."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input file does not exist: {input_path}")

    if not input_path.lower().endswith(".pdf"):
        raise ValueError("Input file must be a PDF (.pdf extension).")

    if not output_path.lower().endswith(".pdf"):
        raise ValueError("Output file must be a PDF (.pdf extension).")

    if not password:
        raise ValueError("Password cannot be empty.")

    try:
        with open(input_path, "rb") as infile:
            reader = PdfReader(infile)

            if len(reader.pages) == 0:
                raise ValueError("The input PDF has no pages.")

            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            # Encrypt with 128-bit encryption
            writer.encrypt(
                user_password=password,
                owner_password=password,
                use_128bit=True
            )

            with open(output_path, "wb") as outfile:
                writer.write(outfile)

    except PdfReadError as e:
        raise PdfReadError(f"Failed to read the PDF file: {e}")
    except Exception as e:
        raise RuntimeError(f"An error occurred while protecting the PDF: {e}")


class PDFProtectorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PDF Protection Tool")
        self.root.geometry("500x250")
        self.root.resizable(False, False)

        # Input file
        self.input_label = tk.Label(root, text="Input PDF:")
        self.input_label.grid(row=0, column=0, padx=10, pady=10, sticky="e")

        self.input_entry = tk.Entry(root, width=40)
        self.input_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        self.browse_input_btn = tk.Button(
            root, text="Browse...", command=self.browse_input
        )
        self.browse_input_btn.grid(row=0, column=2, padx=10, pady=10)

        # Output file
        self.output_label = tk.Label(root, text="Output PDF:")
        self.output_label.grid(row=1, column=0, padx=10, pady=10, sticky="e")

        self.output_entry = tk.Entry(root, width=40)
        self.output_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        self.browse_output_btn = tk.Button(
            root, text="Browse...", command=self.browse_output
        )
        self.browse_output_btn.grid(row=1, column=2, padx=10, pady=10)

        # Password
        self.password_label = tk.Label(root, text="Password:")
        self.password_label.grid(row=2, column=0, padx=10, pady=10, sticky="e")

        self.password_entry = tk.Entry(root, width=40, show="*")
        self.password_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        # Show/hide password checkbox
        self.show_password_var = tk.BooleanVar()
        self.show_password_check = tk.Checkbutton(
            root, text="Show password",
            variable=self.show_password_var,
            command=self.toggle_password_visibility
        )
        self.show_password_check.grid(row=2, column=2, padx=10, pady=10)

        # Protect button
        self.protect_button = tk.Button(
            root, text="Protect PDF", width=20, command=self.on_protect
        )
        self.protect_button.grid(row=3, column=1, pady=20)

        # Status label
        self.status_label = tk.Label(root, text="", fg="blue")
        self.status_label.grid(row=4, column=0, columnspan=3, pady=5)

    def browse_input(self):
        file_path = filedialog.askopenfilename(
            title="Select PDF file",
            filetypes=[("PDF files", "*.pdf")]
        )
        if file_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file_path)

            # Suggest default output name
            base, ext = os.path.splitext(file_path)
            suggested = base + "_protected.pdf"
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, suggested)

    def browse_output(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Save protected PDF as"
        )
        if file_path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file_path)

    def toggle_password_visibility(self):
        if self.show_password_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def on_protect(self):
        input_path = self.input_entry.get().strip()
        output_path = self.output_entry.get().strip()
        password = self.password_entry.get().strip()

        try:
            self.status_label.config(text="Processing...", fg="blue")
            self.root.update_idletasks()

            protect_pdf(input_path, output_path, password)

            self.status_label.config(text="PDF protected successfully!", fg="green")
            messagebox.showinfo("Success", "PDF protected successfully!")

        except (FileNotFoundError, ValueError, PdfReadError, RuntimeError) as e:
            self.status_label.config(text="Error occurred.", fg="red")
            messagebox.showerror("Error", str(e))
        except Exception as e:
            self.status_label.config(text="Unexpected error.", fg="red")
            messagebox.showerror("Error", f"Unexpected error: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFProtectorApp(root)
    root.mainloop()
