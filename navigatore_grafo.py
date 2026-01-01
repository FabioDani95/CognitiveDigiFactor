import sys
from neo4j import GraphDatabase

# --- CONFIGURAZIONE ---
URI = "neo4j+s://eec9600e.databases.neo4j.io"
USER = "neo4j"
PASSWORD = "gxOMOBTYK06kUlHHcsGHm0HgvoFEw5K6Jj4FuHjoVTU" # <--- INSERISCI LA TUA PASSWORD

class GraphNavigator:
    def __init__(self):
        try:
            self.driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
            self.driver.verify_connectivity()
            print("✅ Connesso al Knowledge Graph.")
        except Exception as e:
            print(f"❌ Errore di connessione: {e}")
            sys.exit(1)

    def close(self):
        self.driver.close()

    def mostra_failure_modes(self):
        """
        Mostra: Macchina -> Sintomo -> Guasto
        """
        query = """
        MATCH (eq:Equipment)-[:HAS_SYMPTOM]->(s)-[:INDICATES]->(fm:FailureMode)
        RETURN eq.nome as Macchina, s.descrizione as Sintomo, fm.nome as Guasto, fm.gravita as Gravita
        ORDER BY fm.gravita DESC
        """
        with self.driver.session() as session:
            result = session.run(query)
            print("\n--- 1. ANALISI GUASTI NOTI (FMEA) ---")
            print(f"{'MACCHINA':<20} | {'SINTOMO RILEVATO':<30} | {'GUASTO PROBABILE':<30} | {'GRAVITÀ'}")
            print("-" * 105)
            for record in result:
                # Gestiamo il caso in cui la gravità sia None
                gravita = record['Gravita'] if record['Gravita'] else "N/A"
                print(f"{record['Macchina']:<20} | {record['Sintomo']:<30} | {record['Guasto']:<30} | {gravita}")
            print("-" * 105)

    def mostra_procedure(self):
        """
        Mostra: Guasto -> Procedura -> Manuale
        """
        query = """
        MATCH (fm:FailureMode)-[:RESOLVED_BY]->(p:Procedure)-[:REFERENCES]->(m:ManualSection)
        RETURN fm.nome as Guasto, p.titolo as Procedura, m.titolo as Manuale, m.pagina as Pag
        """
        with self.driver.session() as session:
            result = session.run(query)
            print("\n--- 2. PROCEDURE DISPONIBILI ---")
            for record in result:
                print(f"🔴 PER GUASTO: {record['Guasto']}")
                print(f"   🟢 ESEGUIRE: {record['Procedura']}")
                print(f"   📘 RIFERIMENTO: {record['Manuale']} (Pag. {record['Pag']})")
                print("   . . . . . . . . . . . . . . . . . . .")

    def mostra_step_dettagliati(self):
        """
        Mostra: Procedura -> Step (ordinati leggendo la relazione)
        """
        # CORREZIONE APPLICATA QUI SOTTO: [r:HAS_STEP]
        query = """
        MATCH (p:Procedure)-[r:HAS_STEP]->(s:Step)
        RETURN p.titolo as Procedura, r.ordine as N, s.descrizione as Azione
        ORDER BY p.titolo, r.ordine
        """
        with self.driver.session() as session:
            result = session.run(query)
            print("\n--- 3. STEP OPERATIVI (DA MANUALE) ---")
            current_proc = ""
            for record in result:
                # Raggruppo visivamente per procedura
                if record['Procedura'] != current_proc:
                    print(f"\n📋 {record['Procedura'].upper()}")
                    current_proc = record['Procedura']
                
                # Ora N sarà 1, 2, 3...
                print(f"   [{record['N']}] {record['Azione']}")

def menu():
    app = GraphNavigator()
    
    while True:
        print("\n" + "="*40)
        print("   INTERFACCIA OPERATORE - STARTUP KG")
        print("="*40)
        print("1. Mostra Guasti e Diagnostica")
        print("2. Mostra Procedure e Manuali")
        print("3. Mostra Step Operativi passo-passo")
        print("q. Esci")
        
        scelta = input("\nCosa vuoi stampare? > ")

        if scelta == '1':
            app.mostra_failure_modes()
        elif scelta == '2':
            app.mostra_procedure()
        elif scelta == '3':
            app.mostra_step_dettagliati()
        elif scelta.lower() == 'q':
            print("Chiusura...")
            app.close()
            break
        else:
            print("Scelta non valida.")

if __name__ == "__main__":
    menu()