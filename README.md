# VIDEO-JS Charts and stats
Video.js è un web player, open source, che supporta e permette di riprodurre i formati video dash e hls. Il progetto aggiunge al player anche una sezione per la registrazione delle performance della riproduzione streaming, l'export dei dati e la loro visualizzazione, attraverso grafici, in live.
## Modifiche al progetto
Aggiunta del file _http-streaming-main/scripts/**chart-stats.js**_ contenente funzioni per produrre grafici (Buffer, delay e bandwidth), resettare la cattura e esportare i valori in file con estensione ".csv".
Aggiunta della funzione srr tramite file _http-streaming-main/scripts/**srr.js**_ per il calcolo del ritardo di rete.
Aggiunta dei file docker e del compose per gestire l'avvio dell'intera **architettura** (_compose.yml_ presente nella directory principale).
Aggiunta di una **checkbox** per la selezione di un'altra regola ABR oltre ELASTIC e seguente inclusione della regola dal metodo **simpleSelector** descritto nel file
_http-streaming-main/src/player-selectors.js_ e richiamato in _http-streaming-main/src/videojs-http-streaming.js_
## Pipeline
La pipeline è così costituita:
### FFmpeg script 
Un flusso RTMP viene ricevuto da uno script FFmpeg, in ascolto sull'indirizzo _rtmp://127.0.0.1:1935/stream/test_, il quale si occupa di codificare lo stream in formato DASH. Lo stream codificato viene quindi inoltrato al server Origin.
### Server Origin (server-ffmpeg)
Il server Origin è gestito con Nginx _(nome del container: **server-ffmpeg**)_, riceve la richiesta PUT e salva i chunk ed il manifest nella cartella _/srvffmpeg/files_ per garantire la persistenza. Espone, poi, i contenuti salvati, in particolare il manifest e i relativi segmenti, all'indirizzo:
_http://127.0.0.1/live.mpd_.
Nel compose si copia il file di configurazione e si condivide la cartella files con le segenti righe.
```docker
    volumes:
      - ./srvffmpeg/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./srvffmpeg/files:/usr/share/nginx/html:rw
```
Il server è mappato sulla porta 80 sia interna che esterna
### Player (nginx-videojs)
Il player video viene reso disponibile ai client tramite il container _**nginx-videojs**_, che espone, sempre attraverso Nginx, i file della compilazione Node.js presenti nella cartella /dist, condivisa con il container _videojs_.
La cartella _dist_ viene montate nella posizione _/usr/share/nginx/html_:
```docker
    volumes:
      - ./dist:/usr/share/nginx/html
```

### Compilazione del player Node.js (videojs)
Il progetto Node.js è contenuto e compilato nel container _**videojs**_. Attraverso il seguente comando nel file compose il progetto viene compilato nella cartella output e il contenuto è salvato in maniera permanente nella cartella _dist_.
```docker
    volumes:
      - ./dist:/output 
    command: sh -c "npm install && npm run build && cp -r /app/* /output/"
```
![RAPPRESENTAZIONE GRAFICA DEL FLUSSO](./pipeline.jpg)

## Installazione 
```bash
docker compose build
docker compose up  
```
P.S. Il servizio sarà disponibile quando verra printato sul terminale del compose 
```bash
videojs-1 exited with code 0 
```
## Troubleshooting
1) Se si tenterà di **accedere prima della fine della compilazione** alla pagina 127.0.0.1:8080 verrà generato un errore 403.  
2) Un errore comune nella pipeline è che il server nginx-ffmpeg non riesca a salvare i chunk inviati da FFmpeg con metodo PUT. Errore 500 nel log verbose di docker. Questo è perchè bisogna settare i **permessi di scrittura** e lettura per la cartella srvffmpeg/files dove vengono salvati in maniera persistente i chunk.
```bash
usr@host: ~/path/videojs-ll-metrics/srvffmpeg$ chmod 766 files 
```
## Credits
Il server che salva e serve i frammenti ffmpeg fa uso di [docker-nginx-dav-ext-module](https://github.com/camptocamp/docker-nginx-dav-ext-module)

# TEST
È stato implementato un ambiente di test per confrontare due diversi algoritmi di Adaptive Bitrate (ABR).
Per garantire condizioni di rete identiche e superare il problema delle differenze di profilo, è stata adottata la seguente soluzione.
## chrome1 e chrome2
Sono stati configurati due container Docker basati sull’immagine kasmweb/chrome, entrambi collegati alla rete rete_kasm.
All’interno della cartella Desktop di ciascun container è presente uno script che utilizza tc per impostare lo stesso profilo di rete, mantenendolo sincronizzato tra i due ambienti.

Il container del player (videojs) deve essere aggiunto manualmente alla rete:
```bash
docker network connect rete_kasm videojs
``` 
[controllare i nomi da docker ps]
(si potrebbe automatizzare)

Le due istanze di Chrome sono accessibili via VNC:
chrome1: porta 7000
chrome2: porta 8000
### SCRIPT TC
All'interno dello script è presente la funzione `limit_banda()`, utilizzata per applicare un profilo di rete simulato su tutte le interfacce disponibili (escluse le interfacce `lo`).

La funzione accetta un parametro, ovvero il limite di banda da applicare (es. `5mbit`, `3mbit`, ecc.), e imposta su ciascuna interfaccia:

- una latenza fissa (`DELAY`, es. 55ms),
- una percentuale di perdita di pacchetti (`LOSS`, es. 5%),
- e una limitazione di banda (rate) secondo il parametro passato.

Viene usato `tc` (Traffic Control) per:

1. Rimuovere eventuali regole precedenti;
2. Applicare una coda HTB (Hierarchical Token Bucket);
3. Definire una classe con il rate specificato;
4. Applicare effetti `netem` per simulare condizioni di rete reali (ritardo e perdita).

Questa funzione è chiamata ciclicamente dallo script per alternare la banda tra 5mbit e 3mbit ogni 30 secondi, permettendo test comparativi affidabili tra due ambienti (es. due browser/container) con lo stesso profilo di rete.
### CONNESSIONE A VNC
User : kasm_user
Password: password
## TEST PLAYER
Per ottenere l’indirizzo IP del container videojs (che espone il servizio del player sulla porta 8080), eseguire:
 ```bash
docker network inspect rete_kasm
``` 
Una volta individuato l’IP, è possibile accedere al player da browser tramite:
http://<IP>:8080