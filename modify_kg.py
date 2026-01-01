import sys
from neo4j import GraphDatabase

# --- CONFIGURAZIONE ---
URI = "neo4j+s://eec9600e.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "gxOMOBTYK06kUlHHcsGHm0HgvoFEw5K6Jj4FuHjoVTU" 

class KGAdmin:
    def __init__(self):
        self.driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    
    def close(self):
        self.driver.close()

    def get_labels(self):
        """Ottiene dinamicamente tutte le etichette presenti nel DB"""
        with self.driver.session() as session:
            res = session.run("CALL db.labels()")
            return [record["label"] for record in res]

    def search_nodes(self, label, keyword):
        """
        Cerca nodi di un certo tipo che contengono la parola chiave 
        in una qualsiasi delle loro proprietà stringa.
        """
        query = f"""
        MATCH (n:{label})
        WHERE any(prop in keys(n) WHERE toString(n[prop]) CONTAINS $keyword)
        RETURN elementId(n) as id, properties(n) as props, labels(n) as labels
        LIMIT 5
        """
        with self.driver.session() as session:
            return list(session.run(query, keyword=keyword))

    def get_node_details(self, node_id):
        """Recupera proprietà e relazioni di un nodo specifico"""
        query = """
        MATCH (n) WHERE elementId(n) = $id
        OPTIONAL MATCH (n)-[r]->(target)
        RETURN properties(n) as props, 
               type(r) as rel_type, 
               labels(target) as target_labels, 
               properties(target) as target_props
        """
        with self.driver.session() as session:
            return list(session.run(query, id=node_id))

    def update_property(self, node_id, key, new_value):
        """Modifica dinamica di una proprietà"""
        # Tentiamo di convertire in numero se possibile
        if new_value.isdigit():
            new_value = int(new_value)
        elif new_value.replace('.', '', 1).isdigit():
            new_value = float(new_value)

        query = """
        MATCH (n) WHERE elementId(n) = $id
        SET n[$key] = $val
        RETURN n
        """
        with self.driver.session() as session:
            session.run(query, id=node_id, key=key, val=new_value)
            print("✅ Modifica salvata con successo.")

# --- INTERFACCIA UTENTE (CLI) ---
def main():
    admin = KGAdmin()
    print("\n🔧 KG ADMIN TOOL - REVIEW & MODIFY 🔧")
    
    # 1. SELEZIONE TIPO NODO
    labels = admin.get_labels()
    print("\nQuale tipo di entità vuoi cercare?")
    for i, l in enumerate(labels):
        print(f"{i+1}. {l}")
    
    try:
        choice = int(input("> Seleziona numero: ")) - 1
        selected_label = labels[choice]
    except:
        print("Selezione non valida.")
        return

    # 2. RICERCA
    search_term = input(f"\nCerca {selected_label} (es. nome o id): ")
    nodes = admin.search_nodes(selected_label, search_term)

    if not nodes:
        print("❌ Nessun nodo trovato.")
        return

    print(f"\n🔎 Trovati {len(nodes)} risultati:")
    for i, record in enumerate(nodes):
        # Cerchiamo di mostrare un 'nome' o 'id' per identificare il nodo
        props = record['props']
        display_name = props.get('nome') or props.get('title') or props.get('id') or "Nessun Nome"
        print(f"{i+1}. {display_name} (Props: {len(props)})")

    # 3. SELEZIONE NODO SPECIFICO
    sel_idx = int(input("\nQuale vuoi modificare? (numero) > ")) - 1
    target_node_id = nodes[sel_idx]['id']

    # 4. REVIEW DETTAGLIATA (HITL)
    details = admin.get_node_details(target_node_id)
    current_props = details[0]['props'] # Le proprietà sono uguali per tutte le righe
    
    print("\n" + "="*40)
    print(f"   REVIEW NODO: {selected_label}")
    print("="*40)
    print("PROPRIETÀ ATTUALI:")
    prop_keys = list(current_props.keys())
    for i, k in enumerate(prop_keys):
        print(f"   [{i+1}] {k}: {current_props[k]}")
    
    print("\nRELAZIONI USCENTI (Contesto):")
    unique_rels = set()
    for row in details:
        if row['rel_type']: # Se ha relazioni
            target_name = row['target_props'].get('nome') or row['target_props'].get('id') or "Target"
            rel_str = f"   --[{row['rel_type']}]--> ({row['target_labels'][0]}: {target_name})"
            if rel_str not in unique_rels:
                print(rel_str)
                unique_rels.add(rel_str)
    
    # 5. MODIFICA
    print("\nOpzioni:")
    print("M. Modifica una proprietà esistente")
    print("A. Aggiungi una nuova proprietà")
    print("X. Esci senza salvare")
    
    action = input("> ").upper()

    if action == 'M':
        prop_idx = int(input("Quale proprietà (numero)? > ")) - 1
        key_to_edit = prop_keys[prop_idx]
        print(f"Valore attuale di '{key_to_edit}': {current_props[key_to_edit]}")
        new_val = input("Nuovo valore > ")
        admin.update_property(target_node_id, key_to_edit, new_val)
        
    elif action == 'A':
        new_key = input("Nome nuova chiave (es. 'data_installazione') > ")
        new_val = input("Valore > ")
        admin.update_property(target_node_id, new_key, new_val)
    
    admin.close()

if __name__ == "__main__":
    main()