from neo4j import GraphDatabase

# --- CONFIGURAZIONE ---
URI = "neo4j+s://eec9600e.databases.neo4j.io"  # Il tuo URI Aura
USER = "neo4j"
PASSWORD = "gxOMOBTYK06kUlHHcsGHm0HgvoFEw5K6Jj4FuHjoVTU"  # <--- METTI LA TUA PASSWORD

def pulisci_db(tx):
    """Pialla tutto il database per partire puliti"""
    tx.run("MATCH (n) DETACH DELETE n")
    print("🧹 Database completamente pulito.")

def crea_macchinario_denso(tx):
    """
    Crea 1 Equipment collegato a 3 diverse catene di guasto (Idraulico, Elettrico, Meccanico)
    """
    query = """
    // 1. IL MACCHINARIO (Il centro del grafo)
    MERGE (eq:Equipment {id: 'HP-500', nome: 'HydraPress X-Series', modello: '2023-V2'})

    // 2. I SINTOMI (Cosa vede l'operatore o InfluxDB)
    MERGE (sym_hyd:Symptom {id: 'SYM-01', descrizione: 'Pressione Olio < 80 bar'})
    MERGE (sym_elec:Symptom {id: 'SYM-02', descrizione: 'Allarme Temp. Zona 3 > 280°C'})
    MERGE (sym_mech:Symptom {id: 'SYM-03', descrizione: 'Rumore metallico ciclico'})

    // Colleghiamo la macchina ai sintomi che PUÒ avere (Knowledge Base)
    MERGE (eq)-[:HAS_SYMPTOM]->(sym_hyd)
    MERGE (eq)-[:HAS_SYMPTOM]->(sym_elec)
    MERGE (eq)-[:HAS_SYMPTOM]->(sym_mech)

    // --- RAMO 1: PROBLEMA IDRAULICO ---
    MERGE (fm_hyd:FailureMode {id: 'FM-PUMP', nome: 'Cavitazione Pompa Principale', gravita: 'Alta'})
    MERGE (proc_hyd:Procedure {id: 'PROC-101', titolo: 'Spurgo Aria Circuito Idraulico'})
    MERGE (man_hyd:ManualSection {id: 'MAN-7.2', titolo: 'Manutenzione Pompe', pagina: 112})
    
    // Relazioni Ramo 1
    MERGE (sym_hyd)-[:INDICATES]->(fm_hyd)
    MERGE (fm_hyd)-[:RESOLVED_BY]->(proc_hyd)
    MERGE (proc_hyd)-[:REFERENCES]->(man_hyd)
    
    // Step Procedura Idraulica
    MERGE (proc_hyd)-[:HAS_STEP {ordine: 1}]->(:Step {descrizione: 'Portare la macchina in MANUALE'})
    MERGE (proc_hyd)-[:HAS_STEP {ordine: 2}]->(:Step {descrizione: 'Aprire valvola di spurgo V-22'})
    MERGE (proc_hyd)-[:HAS_STEP {ordine: 3}]->(:Step {descrizione: 'Azionare pompa a impulsi per 10sec'})

    // --- RAMO 2: PROBLEMA ELETTRICO ---
    MERGE (fm_elec:FailureMode {id: 'FM-SSR', nome: 'Relè Stato Solido in Corto', gravita: 'Media'})
    MERGE (proc_elec:Procedure {id: 'PROC-205', titolo: 'Sostituzione Relè SSR'})
    MERGE (man_elec:ManualSection {id: 'MAN-4.5', titolo: 'Schemi Elettrici Armadio A', pagina: 45})

    // Relazioni Ramo 2
    MERGE (sym_elec)-[:INDICATES]->(fm_elec)
    MERGE (fm_elec)-[:RESOLVED_BY]->(proc_elec)
    MERGE (proc_elec)-[:REFERENCES]->(man_elec)

    // Step Procedura Elettrica
    MERGE (proc_elec)-[:HAS_STEP {ordine: 1}]->(:Step {descrizione: 'Spegnere interruttore generale (Main Breaker)'})
    MERGE (proc_elec)-[:HAS_STEP {ordine: 2}]->(:Step {descrizione: 'Applicare lucchetto LOTO'})
    MERGE (proc_elec)-[:HAS_STEP {ordine: 3}]->(:Step {descrizione: 'Sostituire modulo A4 con ricambio K-202'})

    // --- RAMO 3: PROBLEMA MECCANICO ---
    MERGE (fm_mech:FailureMode {id: 'FM-BEAR', nome: 'Usura Cuscinetto Volano', gravita: 'Bassa'})
    MERGE (proc_mech:Procedure {id: 'PROC-300', titolo: 'Ingrassaggio Straordinario'})
    MERGE (man_mech:ManualSection {id: 'MAN-9.1', titolo: 'Piano Lubrificazione', pagina: 200})

    // Relazioni Ramo 3
    MERGE (sym_mech)-[:INDICATES]->(fm_mech)
    MERGE (fm_mech)-[:RESOLVED_BY]->(proc_mech)
    MERGE (proc_mech)-[:REFERENCES]->(man_mech)
    
    // Step Procedura Meccanica
    MERGE (proc_mech)-[:HAS_STEP {ordine: 1}]->(:Step {descrizione: 'Rimuovere carter protezione posteriore'})
    MERGE (proc_mech)-[:HAS_STEP {ordine: 2}]->(:Step {descrizione: 'Iniettare 50g grasso al litio'})
    """
    tx.run(query)
    print("🏗️ Macchinario 'HydraPress' creato con 3 scenari di guasto completi.")

# --- ESECUZIONE ---
if __name__ == "__main__":
    with GraphDatabase.driver(URI, auth=(USER, PASSWORD)) as driver:
        with driver.session() as session:
            # 1. Pulisci
            session.execute_write(pulisci_db)
            # 2. Costruisci denso
            session.execute_write(crea_macchinario_denso)
            print("✅ Finito! Vai su Aura Web e visualizza il risultato.")