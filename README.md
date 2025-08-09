# (INTRODUZIONE) VIDEO-JS Charts and stats
Video.js è un web player open source che supporta e permette la riproduzione dei formati video DASH e HLS. Il progetto aggiunge al player anche una sezione per la registrazione delle performance della riproduzione streaming, l'export dei dati e la loro visualizzazione tramite grafici in tempo reale.
## Modifiche al progetto
* Aggiunto il file _videojs/http-streaming-main/scripts/chart-stats.js_, contenente funzioni per produrre **grafici** (buffer, delay e bandwidth), resettare la cattura ed esportare i valori in file con estensione ".csv".

* Aggiunta la funzione **srr** tramite il file _videojs/http-streaming-main/scripts/srr.js_ per il calcolo del ritardo di rete attraverso la media, con un filtro passa basso, delgli intervalli di tempo in cui arriva un nuovo chunk nel buffer.

* Aggiunti i file Docker e il compose per gestire l'avvio dell'intera architettura (compose.yml presente nella directory principale).

* Aggiunta una checkbox per la selezione di una regola ABR alternativa a ELASTIC, con relativa inclusione della regola nel metodo simpleSelector(), descritto nel file _videojs/http-streaming-main/src/player-selectors.js_, invocato per la decisione della qualità del chunk richiesto al server (_videojs/http-streaming-main/src/videojs-http-streaming.js_).
## Pipeline
## 📦 Contenitori Docker – Descrizione, I/O e Porte

| **Nome Container**   | **Ruolo**                                                                 | **Porte esposte** | **Input**                                                                                  | **Output**                                                                                         |
|----------------------|---------------------------------------------------------------------------|-------------------|---------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| `nginx-server-origin`      | Server **Origin**: salva e serve manifest e segmenti video (DASH)         | `80:80`           |
* Richieste HTTP PUT da FFmpeg (`.mpd` + `.m4s`) 
* Copie via volume dei chunk richiesti nella cartella `/chunks` | Esposizione via HTTP dei file su: `http://127.0.0.1:80/`                                   |
| `videojs`            | Contenitore di **build** del player Video.js                              | _Nessuna_         | Codice sorgente player; dipendenze `npm`                                                  | Player compilato (`index.html`, JS, grafici ecc.) copiato in `./videojs/dist` (via volume `./videojs/dist:/output`) |
| `nginx-videojs`      | Server **frontend**: serve il player Video.js compilato                   | `8080:8080`       | Contenuto statico del player (montato da `./videojs/dist`)                                           | Player accessibile via browser su `http://127.0.0.1:8080`                                           |
| `chrome1`            | Browser **Chrome** controllato via VNC per test ABR                       | `7000:6901`       | 
* Script `tc` per limitazione banda e latenza
* Accesso al player tramite IP container
* Abilitato calcolo gpu tramite _runtime: nvidia_
* Condivisi profili di rete per script tc       | Log file rete (`log.txt`); Comportamento ABR osservabile via interfaccia VNC                    |
| `chrome2`            | Seconda istanza browser **Chrome** (parallela per test comparativi ABR)   | `8000:6901`       | 
* Stesso profilo `tc` di `chrome1`
* Accesso al player tramite IP container
* Abilitato calcolo gpu tramite _runtime: nvidia_
* Condivisi profili di rete per script tc                | Log file rete (`log.txt`); Comportamento ABR osservabile via interfaccia VNC                    |

---

## 🎥 Script e Componenti Esterni

| **Nome/Tipo**         | **Descrizione**                                                                                      | **Input**                                 | **Output**                                |
|-----------------------|------------------------------------------------------------------------------------------------------|-------------------------------------------|--------------------------------------------|
| `FFmpeg script`       | Codifica e invia stream RTMP → DASH al server `server-ffmpeg`                                        | Stream RTMP da OBS o altro (`rtmp://...`) | Manifesto `.mpd` e segmenti `.m4s`         |
| `tc` (in `chromeX`)   | Simula condizioni di rete instabili: delay, perdita, variazione banda                               | Profilo di rete (rate, delay, loss)     | Rete simulata + log test (`log.txt`)       |

Di seguito l'analisi di tutti gli elementi che costituiscono la pipeline già in tabella:
### FFmpeg script
Un flusso RTMP, generato ad esempio da applicativo OBS, viene ricevuto da uno script FFmpeg, in ascolto sull'indirizzo _rtmp://127.0.0.1:1935/stream/test_, che si occupa di codificare lo stream in formato DASH. Lo stream codificato viene quindi inoltrato al server Origin.
![SCHERMATA CONFIGURAZIONE OBS](./Foto_README/confOBS.png)
Nello script è specificata la posizione dell'installazione standard di ffmpeg su Ubuntu in caso di compilazione manuale. Se è stata utilizzata una posizione differente modificare la riga 21 con la posizione corretta:
 ```bash
cd ~/ffmpeg_sources/ffmpeg && \
```

### Server Origin (nginx-server-origin)
Il server Origin è gestito con Nginx _(nome del container: **nginx-server-origin**)_, riceve la richiesta PUT da FFmpeg all'indirizzo _http://127.0.0.1:80/upload/_ e salva i chunk ed il manifest nella cartella _/nginx-server-origin/chunks per garantire la persistenza. Espone, poi, i contenuti salvati (manifest e i relativi segmenti) all'indirizzo:
_http://127.0.0.1:80/live.mpd_.
Nel compose si copia il file di configurazione e si condivide la cartella files con le segenti righe.
```docker
    volumes:
      - ./nginx-server-origin/nginx.conf:/etc/nginx/conf.d/default.conf:ro
      - ./nginx-server-origin/chunks:/usr/share/nginx/html:rw
```
Il server è mappato sulla porta 80 sia interna che esterna.
L'indirizzo a cui è raggiungibile è http://127.0.0.1:80
La configurazione del server nginx di questa componente della pipeline utilizza una versione Alpine compilata con l’estensione _dav-module_ per permettere il salvataggio dei chunk in maniera non bufferizzata direttamente sul disco, tramite protocollo Web DAV.
### Player (nginx-videojs)
Il player video è reso disponibile ai client tramite il container _**nginx-videojs**_, che espone, sempre attraverso Nginx, i file della compilazione Node.js presenti nella cartella ./videojs/dist, condivisa con il container _videojs_ (in cui avviene la compilazione, vedi in seguito).
La cartella _dist_ viene montate nella posizione _/usr/share/nginx/html_:
```docker
    volumes:
      - ./videojs/dist:/usr/share/nginx/html
```
L'indirizzo a cui è raggiungibile è http://127.0.0.1:8080
e mappa la porta 8080 interna alla 8080 esterna.
A differenza del server origin il player è esposto attraverso una versione Nginx-Alpine semplice.
### Compilazione del player Node.js (videojs)
Il progetto Node.js è contenuto e compilato nel container _**videojs**_. Attraverso il seguente comando nel file compose, il progetto viene compilato nella cartella output e il contenuto è salvato in maniera permanente nella cartella _./videojs/dist_.
```docker
    volumes:
      - ./videojs/dist:/output 
    command: sh -c "npm install && npm run build && cp -r /app/* /output/"
```
![RAPPRESENTAZIONE GRAFICA DEL FLUSSO](./Foto_README/pipeline.jpg)

## Installazione 
L'installazione può essere eseguita in due modalità: 
1. Lanciando lo script [text](debug_scripts/run_logging_videojs_compilation.sh) e, al termine, avviando i container con il compose:
```bash
docker compose build
docker compose up  
```
2. Decommentando la riga _command_ del compose e lanciando direttamente:
```bash
docker compose build
docker compose up  
```
Questo compilerà ogni volta il progetto node all'avvio, quindi sarà meno veloce del primo metodo.
P.S.: In questo caso il servizio sarà disponibile quando verra printato sul terminale del compose 
```bash
videojs-1 exited with code 0 
```

### Credits
Il server che salva e serve i frammenti ffmpeg fa uso di [docker-nginx-dav-ext-module](https://github.com/camptocamp/docker-nginx-dav-ext-module)

# TEST
È stato implementato un ambiente di test, nella cartella **AMBIENTE\_TEST**, per confrontare due diversi algoritmi di Adaptive Bitrate (ABR), risolvendo il problema di dover garantire condizioni di rete identiche e dando la possibilità di modificare i profili di rete a proprio piacimento. È stata adottata la seguente soluzione:
## chrome1 e chrome2
Sono stati configurati due container Docker basati sull’immagine kasmweb/chrome, entrambi collegati alla rete di nome "ambiente_test_rete_kasm".
All’interno della cartella _Desktop_ di ciascun container è presente uno script che utilizza tc per impostare lo stesso profilo di rete, mantenendolo sincronizzato tra i due ambienti.
I container chrome1 e chrome2 permettono l'esecuzione del browser chrome e la riproduzione di contenuti dal player, dopo aver incluso il container del player stesso nella rete:
```bash
docker network connect ambiente_test_rete_kasm videojs-ll-metrics-nginx-videojs-1
``` 
[controllare i nomi da docker ps]

Le due istanze di Chrome sono accessibili via VNC agli indirizzi:
chrome1:  https://127.0.0.1:7000
chrome2:  https://127.0.0.1:8000
(le porte esterne mappano la porta interna al docker 6901)
Le configurazioni con il compose per lanciare i due container sono contenuti nella cartella _./AMBIENTE\_TEST_.
Nella stessa cartella è possibile trovare uno script bash per automatizzare anche la creazione della rete con il container del player.
Nel compose si può notare che è condivisa ai due container la cartella _/lib/modules_ della macchina host, montata nella stessa posizione nel container, per consentire l’utilizzo dell’interfaccia IFB (/lib/modules/6.14.0-27-generic/kernel/drivers/net/ifb.ko.zst).
È stata montata, nella stessa posizione, dello script _tc_ (_/Desktop_) una cartella contenente i profili di rete standard usati per i test.
Per L'esfiltrazione dei dati sono state condivise le cartelle di Download dei due container kasm associandole rispettivamentea:
* datiChrome1 per il container con porta 7000 (test DYNAMIC)
* datiChrome2 per il container con porta 8000 (test ELASTIC)
### CREDENZIALI CONNESSIONE A VNC
User : kasm_user<br>
Password: password
## TEST PLAYER
Per ottenere l’indirizzo IP del container videojs (che espone il servizio del player sulla porta 8080), dopo averlo aggiunto alla rete, eseguire:
 ```bash
docker network inspect ambiente_test_rete_kasm
``` 
Una volta individuato l’IP, è possibile accedere al player da browser al player tramite:
http://<IP>:8080
Avviando lo script di connessione automatico _./AMBIENTE\_TEST/add-network.sh_ l'IP assegnato verrà mostrato automaticamente
### SCRIPT TC
Per far funzionare lo script, assicurarsi che il modulo ifb sia caricato sul computer host:
```bash
sudo modprobe ifb

```
All’interno dello script è presente la funzione `limit_banda()`, che applica un profilo di rete simulato su tutte le interfacce disponibili, esclusa l'interfaccia di _loopback_ (`lo`).

La funzione accetta un parametro per il limite di banda (es. `5mbit`, `3mbit`) e imposta su ogni interfaccia:

* una latenza fissa (`DELAY`, es. 55ms),
* una percentuale di perdita di pacchetti (`LOSS`, es. 5%),
* e limita in un range la velocità di banda (`rate` e `ceil`) secondo il parametro passato.

Viene usato `tc` (Traffic Control) per:

1. Rimuovere eventuali regole precedenti;
2. Applicare una coda HTB (Hierarchical Token Bucket);
3. Definire una classe con il rate specificato;
4. Applicare effetti `netem` per simulare condizioni di rete reali (ritardo e perdita).

Questa funzione è chiamata ciclicamente dallo script per alternare la banda tra 5mbit e 3mbit ogni 30 secondi, permettendo test comparativi affidabili tra due ambienti (es. due browser/container) con lo stesso profilo di rete.
Cambiando le regole dello script tc si possono impostare profili di rete differenti.<br>
![RAPPRESENTAZIONE GRAFICA DELL'AMBIENTE DI TEST](./Foto_README/test.jpg).

Nello script tc è possibile selezionare dei profili di rete presi, e adattati secondo la configurazione di questo test, differente rispetto a quella in cui erano stati usati, dalla [acm-mmsys-2020-grand-challenge](https://github.com/twitchtv/acm-mmsys-2020-grand-challenge/blob/master/fast-network-patterns.js).
I profili sono stati modificati applicando un incremento lineare alle velocità di rete. In particolare, si è stimato un incremento euristico di _0.4 mbit_ per il caricamento delle **risorse** della **pagina** **e** altre **attività** del **container**, sommato alla _differenza_ tra _0.7 mbit_ (minimo valore qualità video usato per i test) _e_ il _minimo valore del profilo originale_. **La somma costituisce il coefficiente di incremento delle velocità**.
Per modificare il profilo selezionato basta cambiare le variabili `PROFILE_TYPE` (nome profilo selezionato) e `PROFILE_FILE` (path assoluta del file profilo).
# grafici.py
I dati salvati nelle cartelle datiChrome1 e datiChrome2 vengono elaborati dal file grafici.py. Nel file si implementa una pulizia dei dati tramite maschera outlier, calcolata con Z-score robusto, e si plottano i grafici per il confronto degli ABR.
# DEBUG SCRIPTS
Nella cartella _/debug\_scripts_ sono presenti script per lanciare singolarmente i container e attivare il sistema di logging.
# Troubleshooting
1) Se si tenterà di **accedere prima della fine della compilazione** alla pagina 127.0.0.1:8080 verrà generato un errore 403.  
2) Un errore comune nella pipeline è che il server nginx-ffmpeg non riesca a salvare i chunk inviati da FFmpeg con metodo PUT. Errore 500 nel log verbose di docker. Questo è perchè bisogna settare i **permessi di scrittura** e lettura per la cartella srvffmpeg/files dove vengono salvati in maniera persistente i chunk.
```bash
usr@host: ~/path/videojs-ll-metrics/srvffmpeg$ chmod 766 files 
```
3) In caso di errore nell'avvio dello script ffmpeg assicurarsi che la posizione dell'installazione standard di ffmpeg su ubuntu se viene compilato, in caso modificare la riga 21 con la posizione corretta:
 ```bash
cd ~/ffmpeg_sources/ffmpeg && \
```
4) I container dell'ambiente di test hanno l'accelerazione video abilitata. Per permettere ciò installare le dipendenze di nvidia:
```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg \
  && curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
    sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
    sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update

export NVIDIA_CONTAINER_TOOLKIT_VERSION=1.17.8-1
  sudo apt-get install -y \
      nvidia-container-toolkit=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
      nvidia-container-toolkit-base=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
      libnvidia-container-tools=${NVIDIA_CONTAINER_TOOLKIT_VERSION} \
      libnvidia-container1=${NVIDIA_CONTAINER_TOOLKIT_VERSION}
```
Se i container non si avviano ancora controllare che nel file /etc/docker/daemon.json ci sia:
```json
{
  "runtimes": {
    "nvidia": {
      "path": "nvidia-container-runtime",
      "runtimeArgs": []
    }
  }
}
```
Se non esiste il file crearlo e dopo averlo modificato effettuare
```bash
sudo systemctl restart docker
```