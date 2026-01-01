from neo4j import GraphDatabase
import sys

URI = "neo4j+s://eec9600e.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "gxOMOBTYK06kUlHHcsGHm0HgvoFEw5K6Jj4FuHjoVTU"

# FUNZIONE DI SCRITTURA: Crea il nodo Operatore e la relazione
def query_aggiungi_operatore(tx, nome_op, id_macchina):
    query = """
    MATCH (m:Asset {id: $id_m})
    CREATE (o:Operatore {nome: $nome_o, ruolo: 'Manutentore'})
    CREATE (o)-[:RESPONSABILE_DI]->(m)
    RETURN o.nome as operatore, m.nome as macchina
    """
    result = tx.run(query, nome_o=nome_op, id_m=id_macchina)
    return result.single()

def esegui_test_e_scrittura():
    try:
        driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
        driver.verify_connectivity()
        print("✅ Connessione riuscita!")

        with driver.session() as session:
            # AZIONE: Scriviamo nel grafo
            print("--- Creazione Operatore in corso... ---")
            res = session.execute_write(query_aggiungi_operatore, "Fabio", "PRESSA-01")
            
            if res:
                print(f"✅ Successo: {res['operatore']} è ora responsabile di {res['macchina']}")
            else:
                print("⚠️ Errore: Non ho trovato la PRESSA-01. L'hai creata su Aura?")

        driver.close()
    except Exception as e:
        print(f"❌ Errore: {e}")

if __name__ == "__main__":
    esegui_test_e_scrittura()