import json
import os
import sys

class DatabaseManager:
    def __init__(self, filename="inventory.json"):
        # Garante que o arquivo esteja na pasta 'data' relativa à raiz do projeto
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            # Sobe um nível para a raiz a partir de 'src/'
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        data_dir = os.path.join(base_dir, "data")
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
            
        self.filename = os.path.join(data_dir, filename)
        self.data = self.load_data()

    def load_data(self):
        if not os.path.exists(self.filename):
            return []
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    def save_data(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            return True
        except IOError:
            return False

    def add_item(self, codigo, nome, quantidade, minimo, maximo):
        new_id = max([item['id'] for item in self.data], default=0) + 1
        item = {
            "id": new_id,
            "codigo": str(codigo),
            "nome": nome,
            "quantidade": int(quantidade),
            "minimo": int(minimo),
            "maximo": int(maximo)
        }
        self.data.append(item)
        return self.save_data()

    def remove_item(self, item_id):
        self.data = [item for item in self.data if item['id'] != item_id]
        return self.save_data()

    def adjust_quantity(self, item_id, delta):
        for item in self.data:
            if item['id'] == item_id:
                item['quantidade'] = max(0, item['quantidade'] + int(delta))
                break
        return self.save_data()

    def get_all(self):
        return self.data
