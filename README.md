# VIDEO-JS Charts and stats
Video.js è un web player, open source, che supporta e permette di riprodurre i formati video dash e hls. Il progetto aggiunge al player anche una sezione per la registrazione delle performance della riproduzione streaming, l'export dei dati e la loro visualizzazione, attraverso grafici, in live.
## Modifiche al progetto
Aggiunta del file chart-stats.js in http-streaming-main/scripts contenente funzioni per produrre grafici (Buffer, delay e bandwidth), resettare la cattura e esportare i valori in file con estensione ".csv" .
Aggiunta dei file docker per gestire l'avvio del player e di nginx (relativo file di configurazione presente nella directory principale).
## Installazione 
```bash
docker compose build  # Costruisce le immagini
docker compose up  
#Avvia i container: (1)Node (build videojs) (2)Nginx (espone player su localhost:8080)
```
P.S. Il servizio sarà disponibile quando verra printato sul terminale del compose 
```bash
videojs-1 exited with code 0 
```
Se si tenterà di accedere prima alla pagina 127.0.0.1:8080 verrà generato un errore 403.   
## Credits
Il server che salva e serve i frammenti ffmpeg fa uso di [docker-nginx-dav-ext-module](https://github.com/camptocamp/docker-nginx-dav-ext-module)
