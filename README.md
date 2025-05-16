Aggiunta del file chart-stats.js in http-streaming-main/scripts con funzioni per produrre grafici (Buffer, delay e bandwidth) e resettare la cattura e esportare i valori in file con estensione .csv.

Nella directory del progetto ci sono i file di avvio del docker, con cui si fa avviare node e nginx e il file di configurazione di quest'ultimo. 
Il container mappa la porta 500 locale con la 8080 su cui il docker espone il servizio. C'è anche un file compose.yml per rendere l'avvio più semplice.