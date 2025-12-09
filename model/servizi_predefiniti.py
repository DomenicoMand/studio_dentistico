from model.servizio import Servizio

# Lista di servizi offerti dallo studio dentistico
SERVIZI = [
    Servizio("Ortodonzia fissa", 2500.0, 3, 90, "Impianto dentale fisso"),
    Servizio("Ortodonzia mobile", 1800.0, 2, 80, "Protesi dentale mobile"),
    Servizio("Igiene orale", 80.0, 1, 45, "Pulizia dentale professionale"),
    Servizio("Cura caria", 120.0, 1, 60, "Trattamento carie"),
    Servizio("Visita di controllo", 50.0, 1, 30, "Controllo periodico"),
    Servizio("Sbiancamento", 200.0, 2, 60, "Trattamento estetico di sbiancamento"),
]
