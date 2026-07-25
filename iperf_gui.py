#!/usr/bin/env python3
"""
GUI iPerf3 - Serveur ou Client
Remplace le script _iPerf.bat avec une interface graphique Tkinter.
Nécessite iperf3.exe dans le même dossier que ce script, ou dans le PATH.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import threading
import os
import sys

IPERF_EXE = "iperf3.exe"  # doit être dans le PATH, ou modifie ce chemin


class IperfGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("iPerf3 GUI - Tiago Meira")
        self.root.geometry("640x560")
        self.root.minsize(560, 480)

        self.process = None
        self.mode = tk.StringVar(value="client")

        self._build_ui()
        self._update_mode_fields()

    # ---------- UI ----------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        # --- Mode selection ---
        mode_frame = ttk.LabelFrame(self.root, text="Mode")
        mode_frame.pack(fill="x", **pad)

        ttk.Radiobutton(
            mode_frame, text="Serveur", value="serveur",
            variable=self.mode, command=self._update_mode_fields
        ).pack(side="left", padx=10, pady=6)
        ttk.Radiobutton(
            mode_frame, text="Client", value="client",
            variable=self.mode, command=self._update_mode_fields
        ).pack(side="left", padx=10, pady=6)

        # --- Chemin iperf3.exe ---
        path_frame = ttk.LabelFrame(self.root, text="Emplacement iperf3.exe")
        path_frame.pack(fill="x", **pad)

        self.exe_path_var = tk.StringVar(value=IPERF_EXE)
        ttk.Entry(path_frame, textvariable=self.exe_path_var).pack(
            side="left", fill="x", expand=True, padx=(10, 6), pady=6
        )
        ttk.Button(path_frame, text="Parcourir...", command=self._browse_exe).pack(
            side="left", padx=(0, 10), pady=6
        )

        # --- Client options ---
        self.client_frame = ttk.LabelFrame(self.root, text="Options client")
        self.client_frame.pack(fill="x", **pad)

        ttk.Label(self.client_frame, text="Adresse IP du serveur :").grid(
            row=0, column=0, sticky="w", padx=10, pady=6
        )
        self.ip_var = tk.StringVar()
        ttk.Entry(self.client_frame, textvariable=self.ip_var).grid(
            row=0, column=1, sticky="ew", padx=10, pady=6
        )

        ttk.Label(self.client_frame, text="Nombre de flux (-P) :").grid(
            row=1, column=0, sticky="w", padx=10, pady=6
        )
        self.streams_var = tk.StringVar(value="1")
        ttk.Spinbox(
            self.client_frame, from_=1, to=128, textvariable=self.streams_var, width=8
        ).grid(row=1, column=1, sticky="w", padx=10, pady=6)

        self.reverse_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.client_frame, text="Mode reverse (-R)", variable=self.reverse_var
        ).grid(row=2, column=0, columnspan=2, sticky="w", padx=10, pady=6)

        self.client_frame.columnconfigure(1, weight=1)

        # --- Buttons ---
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", **pad)

        self.run_btn = ttk.Button(btn_frame, text="▶ Lancer", command=self._run)
        self.run_btn.pack(side="left", padx=(10, 6))

        self.stop_btn = ttk.Button(
            btn_frame, text="■ Arrêter", command=self._stop, state="disabled"
        )
        self.stop_btn.pack(side="left")

        ttk.Button(btn_frame, text="Effacer la console", command=self._clear_console).pack(
            side="right", padx=10
        )

        # --- Console output ---
        console_frame = ttk.LabelFrame(self.root, text="Sortie")
        console_frame.pack(fill="both", expand=True, **pad)

        self.console = tk.Text(
            console_frame, bg="#1e1e1e", fg="#dcdcdc", insertbackground="white",
            font=("Consolas", 10), wrap="word"
        )
        self.console.pack(side="left", fill="both", expand=True, padx=(6, 0), pady=6)

        scrollbar = ttk.Scrollbar(console_frame, command=self.console.yview)
        scrollbar.pack(side="right", fill="y", pady=6, padx=(0, 6))
        self.console.config(yscrollcommand=scrollbar.set)

        # --- Status bar ---
        self.status_var = tk.StringVar(value="Prêt.")
        ttk.Label(self.root, textvariable=self.status_var, anchor="w").pack(
            fill="x", padx=10, pady=(0, 6)
        )

    def _browse_exe(self):
        path = filedialog.askopenfilename(
            title="Sélectionner iperf3.exe",
            filetypes=[("Exécutable", "*.exe"), ("Tous les fichiers", "*.*")],
        )
        if path:
            self.exe_path_var.set(path)

    def _update_mode_fields(self):
        if self.mode.get() == "client":
            for child in self.client_frame.winfo_children():
                child.configure(state="normal")
        else:
            for child in self.client_frame.winfo_children():
                try:
                    child.configure(state="disabled")
                except tk.TclError:
                    pass

    # ---------- Logic ----------
    def _build_command(self):
        exe = self.exe_path_var.get().strip() or IPERF_EXE

        if self.mode.get() == "serveur":
            return [exe, "-s"]

        ip = self.ip_var.get().strip()
        streams = self.streams_var.get().strip()

        if not ip:
            messagebox.showwarning("Champ manquant", "Merci de renseigner l'adresse IP du serveur.")
            return None
        if not streams.isdigit():
            messagebox.showwarning("Valeur invalide", "Le nombre de flux doit être un entier.")
            return None

        cmd = [exe, "-c", ip, "-P", streams]
        if self.reverse_var.get():
            cmd.append("-R")
        return cmd

    def _run(self):
        if self.process is not None:
            return

        cmd = self._build_command()
        if cmd is None:
            return

        self._log(f"$ {' '.join(cmd)}\n\n")
        self.status_var.set("En cours d'exécution...")
        self.run_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        threading.Thread(target=self._execute, args=(cmd,), daemon=True).start()

    def _execute(self, cmd):
        try:
            creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                creationflags=creationflags,
            )
            for line in self.process.stdout:
                self._log(line)
            self.process.wait()
            self._log(f"\n[Processus terminé, code {self.process.returncode}]\n")
        except FileNotFoundError:
            self._log(f"\n[Erreur] Impossible de trouver : {cmd[0]}\n"
                       f"Vérifie le chemin vers iperf3.exe.\n")
        except Exception as e:
            self._log(f"\n[Erreur] {e}\n")
        finally:
            self.process = None
            self.root.after(0, self._on_finished)

    def _on_finished(self):
        self.run_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("Prêt.")

    def _stop(self):
        if self.process is not None:
            try:
                self.process.terminate()
                self._log("\n[Processus arrêté par l'utilisateur]\n")
            except Exception as e:
                self._log(f"\n[Erreur à l'arrêt] {e}\n")

    def _log(self, text):
        def append():
            self.console.insert("end", text)
            self.console.see("end")
        self.root.after(0, append)

    def _clear_console(self):
        self.console.delete("1.0", "end")


def main():
    root = tk.Tk()
    try:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
    except Exception:
        pass
    app = IperfGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
