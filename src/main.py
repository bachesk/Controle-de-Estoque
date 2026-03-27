import customtkinter as ctk
from tkinter import messagebox, ttk
from database import DatabaseManager
import os

# Configuração visual do CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CadastroWindow(ctk.CTkToplevel):
    def __init__(self, parent, db_callback):
        super().__init__(parent)
        self.parent = parent
        self.db_callback = db_callback
        
        self.title("Cadastrar Novo Item")
        self.geometry("400x450")
        self.resizable(False, False)
        
        self.after(200, lambda: self.focus_force())
        self.grab_set()

        self.label = ctk.CTkLabel(self, text="CADASTRO DE PRODUTO", font=ctk.CTkFont(size=18, weight="bold"))
        self.label.pack(pady=20)

        self.codigo_entry = ctk.CTkEntry(self, placeholder_text="Código do Item", width=300)
        self.codigo_entry.pack(pady=10)

        self.nome_entry = ctk.CTkEntry(self, placeholder_text="Nome do Produto", width=300)
        self.nome_entry.pack(pady=10)

        self.qtd_entry = ctk.CTkEntry(self, placeholder_text="Quantidade Atual", width=300)
        self.qtd_entry.pack(pady=10)

        self.min_entry = ctk.CTkEntry(self, placeholder_text="Estoque Mínimo", width=300)
        self.min_entry.pack(pady=10)

        self.max_entry = ctk.CTkEntry(self, placeholder_text="Estoque Máximo", width=300)
        self.max_entry.pack(pady=10)

        self.save_button = ctk.CTkButton(self, text="Salvar Item", command=self.save_item)
        self.save_button.pack(pady=30)

    def save_item(self):
        codigo = self.codigo_entry.get()
        nome = self.nome_entry.get()
        qtd = self.qtd_entry.get()
        v_min = self.min_entry.get()
        v_max = self.max_entry.get()

        if not all([codigo, nome, qtd, v_min, v_max]):
            messagebox.showwarning("Aviso", "Todos os campos devem ser preenchidos!")
            return

        try:
            self.db_callback(codigo, nome, qtd, v_min, v_max)
            self.destroy()
        except ValueError:
            messagebox.showerror("Erro", "Quantidade, Mínimo e Máximo devem ser números!")

class InventoryApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.db = DatabaseManager()
        
        # Configuração da Janela
        self.title("Controle de Estoque Profissional")
        self.geometry("1200x650")
        
        # Layout Principal
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra Lateral (Menu)
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="CONTROLE DE ESTOQUE\nGERENCIAMENTO", font=ctk.CTkFont(size=18, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 20))

        # Botão de Cadastro
        self.add_button = ctk.CTkButton(self.sidebar, text="Cadastrar Item", fg_color="#1f538d", height=40, font=ctk.CTkFont(weight="bold"), command=self.open_cadastro)
        self.add_button.grid(row=1, column=0, padx=20, pady=(10, 10))

        # Botão de Remover
        self.del_button = ctk.CTkButton(self.sidebar, text="Remover Item Selecionado", fg_color="#d32f2f", hover_color="#b71c1c", command=self.remove_selected)
        self.del_button.grid(row=2, column=0, padx=20, pady=10)

        # Divisor Visual
        self.sep = ctk.CTkLabel(self.sidebar, text="--- CONTROLE ---", font=ctk.CTkFont(size=12))
        self.sep.grid(row=3, column=0, padx=20, pady=(30, 5))

        # Botões de Ajuste
        self.add_qty_button = ctk.CTkButton(self.sidebar, text="Abastecer (+)", fg_color="#2e7d32", hover_color="#1b5e20", command=lambda: self.adjust_stock(1))
        self.add_qty_button.grid(row=4, column=0, padx=20, pady=5)

        self.sub_qty_button = ctk.CTkButton(self.sidebar, text="Retirar (-)", fg_color="#ef6c00", hover_color="#e65100", command=lambda: self.adjust_stock(-1))
        self.sub_qty_button.grid(row=5, column=0, padx=20, pady=5)

        # Rodapé da Sidebar
        self.credits_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.credits_frame.grid(row=10, column=0, sticky="s", pady=20)
        
        self.credits_label = ctk.CTkLabel(self.credits_frame, text="Desenvolvido por:\nEduardo Bachesk\neduardobachesk@gmail.com", font=ctk.CTkFont(size=10, slant="italic"), text_color="gray")
        self.credits_label.pack()
        
        self.version_label = ctk.CTkLabel(self.credits_frame, text="v1.2.0", font=ctk.CTkFont(size=10, weight="bold"), text_color="#1f538d")
        self.version_label.pack(pady=(5, 0))

        # Conteúdo Central (Tabela)
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(1, weight=1)

        # Campo de Busca
        self.search_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        self.search_frame.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="ew")
        self.search_frame.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(self.search_frame, placeholder_text="Buscar por nome ou código...", height=35)
        self.search_entry.grid(row=0, column=0, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda e: self.update_table())

        self.clear_search_button = ctk.CTkButton(self.search_frame, text="Limpar", width=60, height=35, fg_color="#444444", hover_color="#333333", command=self.clear_search)
        self.clear_search_button.grid(row=0, column=1, padx=(10, 0))

        # Configuração da Tabela (Treeview)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", 
                        background="#2b2b2b", 
                        foreground="white", 
                        fieldbackground="#2b2b2b", 
                        borderwidth=0,
                        font=("Segoe UI", 10))
        style.map("Treeview", background=[('selected', '#1f538d')])
        style.configure("Treeview.Heading", background="#1a1a1a", foreground="white", borderwidth=0, font=("Segoe UI", 11, "bold"))

        self.tree = ttk.Treeview(self.main_content, columns=("ID", "Codigo", "Nome", "Qtd", "Min", "Max", "Status"), show='headings')
        self.tree.heading("ID", text="ID")
        self.tree.heading("Codigo", text="Código")
        self.tree.heading("Nome", text="Produto")
        self.tree.heading("Qtd", text="Quantidade")
        self.tree.heading("Min", text="Mín")
        self.tree.heading("Max", text="Máx")
        self.tree.heading("Status", text="Status")

        self.tree.column("ID", width=40, anchor="center")
        self.tree.column("Codigo", width=100, anchor="center")
        self.tree.column("Nome", width=250)
        self.tree.column("Qtd", width=100, anchor="center")
        self.tree.column("Min", width=80, anchor="center")
        self.tree.column("Max", width=80, anchor="center")
        self.tree.column("Status", width=120, anchor="center")

        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.update_table()

    def update_table(self):
        search_query = self.search_entry.get().lower()
        
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        for item in self.db.get_all():
            nome = item.get('nome', '').lower()
            codigo = item.get('codigo', '').lower()
            
            if search_query and search_query not in nome and search_query not in codigo:
                continue

            status = "Normal"
            tags = ()
            if item.get('quantidade', 0) <= item.get('minimo', 0):
                status = "ESTOQUE BAIXO"
                tags = ('low_stock',)
            elif item.get('quantidade', 0) >= item.get('maximo', 0):
                status = "EXCESSO"
                tags = ('high_stock',)

            codigo_val = item.get('codigo', '---')
            self.tree.insert("", "end", values=(item['id'], codigo_val, item['nome'], item['quantidade'], item['minimo'], item['maximo'], status), tags=tags)
        
        self.tree.tag_configure('low_stock', foreground="#ff4444")
        self.tree.tag_configure('high_stock', foreground="#44ff44")

    def clear_search(self):
        self.search_entry.delete(0, 'end')
        self.update_table()

    def open_cadastro(self):
        CadastroWindow(self, self.add_item_db)

    def add_item_db(self, codigo, nome, qtd, v_min, v_max):
        self.db.add_item(codigo, nome, qtd, v_min, v_max)
        self.update_table()

    def remove_selected(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Aviso", "Selecione um item para remover!")
            return
        
        item_id = self.tree.item(selected_item)['values'][0]
        if messagebox.askyesno("Confirmar", f"Deseja remover o item ID {item_id}?"):
            self.db.remove_item(item_id)
            self.update_table()

    def adjust_stock(self, multiplier):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Aviso", "Selecione um item na tabela primeiro!")
            return

        item_values = self.tree.item(selected_item)['values']
        item_id = item_values[0]
        item_nome = item_values[2]
        
        titulo = "Abastecer Estoque" if multiplier > 0 else "Retirar do Estoque"
        msg = f"Quantidade a {'adicionar' if multiplier > 0 else 'retirar'} para '{item_nome}':"
        
        dialog = ctk.CTkInputDialog(text=msg, title=titulo)
        val = dialog.get_input()
        
        if val is None or val == "":
            return

        try:
            delta = int(val) * multiplier
            self.db.adjust_quantity(item_id, delta)
            self.update_table()
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira um número inteiro válido!")

if __name__ == "__main__":
    app = InventoryApp()
    app.mainloop()
