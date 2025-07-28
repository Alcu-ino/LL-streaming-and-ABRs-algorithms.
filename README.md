# VIDEO-JS Charts and stats
Video.js è un web player, open source, che supporta e permette di riprodurre i formati video dash e hls. Il progetto aggiunge al player anche una sezione per la registrazione delle performance della riproduzione streaming, l'export dei dati e la loro visualizzazione, attraverso grafici, in live.
## Modifiche al progetto
Aggiunta del file http-streaming-main/scripts/chart-stats.js contenente funzioni per produrre grafici (Buffer, delay e bandwidth), resettare la cattura e esportare i valori in file con estensione ".csv".
Aggiunta della funzione srr tramite file http-streaming-main/scripts/srr.js per il calcolo del ritardo di rete.
Aggiunta dei file docker per gestire l'avvio del player e di nginx (relativo file di configurazione presente nella directory principale).
Aggiunta di una checkbox per la selezione di un'altra regola ABR oltre ELASTIC, e seguente inclusione della regola dal metodo simpleSelector descritto nel file "http-streaming-main/src/player-selectors.js" e richiamato in "http-streaming-main/src/videojs-http-streaming.js"
## Pipeline
La pipeline è così costituita:

Un flusso RTMP viene ricevuto da uno script FFmpeg,in ascolto sull'indirizzo (rtmp://127.0.0.1:44444/stream/test)  , il quale si occupa di codificare lo stream in formato DASH. Lo stream codificato viene quindi inoltrato al server Origin (nome del container: server-ffmpeg-1), dove viene salvato ed esposto tramite un manifest e i relativi segmenti all'indirizzo:
http://127.0.0.1/live.mpd.

Il player video viene reso disponibile al client tramite il container nginx-videojs-1, che serve i file presenti nella cartella /dist, condivisa con il container videojs-1, in cui è compilato il progetto Node.js.
![RAPPRESENTAZIONE GRAFICA DEL FLUSSO](./pipeline.jpg)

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
## Troubleshooting
1) Se si tenterà di accedere prima alla pagina 127.0.0.1:8080 verrà generato un errore 403.  
2) Un errore comune nella pipeline è che il server nginx-ffmpeg non riesca a salvare i chunk inviati da ffmpeg con metodo PUT. Errore 500 nel log verbose di docker. Questo è perchè bisogna settare i permessi di scrittura e lettura per la cartella srvffmpeg/files dove vengono salvati in maniera persistente i chunk. 
## Credits
Il server che salva e serve i frammenti ffmpeg fa uso di [docker-nginx-dav-ext-module](https://github.com/camptocamp/docker-nginx-dav-ext-module)