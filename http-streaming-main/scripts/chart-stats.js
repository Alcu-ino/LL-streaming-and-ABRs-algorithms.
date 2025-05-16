let bufferChart = null;
let updateInterval = null;
//funzione definizione label grafico e legenda
function initChart() {
    const ctx = document.getElementById('grafico').getContext('2d');
    bufferChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Buffer (s)',
                    borderColor: 'green',
                    data: [],
                    fill: false,
                },
                {
                    label: 'Bitrate download (kbps)',
                    borderColor: 'red',
                    data: [],
                    fill: false,
                },
                {
                    label: 'Bitrate Video (kbps)',
                    borderColor: 'blue',
                    data: [],
                    fill: false,
                },
                {
                    label: 'Delay (s)',
                    borderColor: 'yellow',
                    data: [],
                    fill: false,
                },
            ]
        },
        options: {
            scales: {
                x: { title: { display: true, text: 'Tempo del video' } },
                y: { title: { display: true, text: 'Valori' }, beginAtZero: true }
            }
        }
    });
}

function updateChartData() {
    try {
        const playlist = player.tech_.vhs.playlists.media();
        const currentTime = player.currentTime();
        const buffered = player.buffered();
        const seekable = player.seekable();        
        let delay = 0;
        let liveEdge = 0;
        
        let bufferedEnd = buffered.end(buffered.length-1) - currentTime; 
        //prende ultimo tempo dell'ultimo elemento nel buffer e fa delta con tempo di riproduzione corrente (ho escluso dal buffer eventi passati anche se presenti in questa maniera) potrebbe essere sostituito con bufferedEnd()
        let bufferTime = 0;
        if(buffered.length < 0 || bufferedEnd < 0){
            bufferTime = 0;
        } else {
            bufferTime = buffered.end(buffered.length-1) - currentTime;;
        }
        // può essere negativo quando va in rebuffering, quindi in realtà buffer nullo

        bufferChart.data.labels.push(currentTime);
        bufferChart.data.datasets[0].data.push(bufferTime);
        
	//prende bandwidth stimata e bitrate direttamente dal manifest (su alcuni manifest settati male ES rai non c'è dichiarazione del bitrate) 
        if (playlist && playlist.attributes) {
            bufferChart.data.datasets[1].data.push(player.tech_.vhs.bandwidth / 1024);
            bufferChart.data.datasets[2].data.push(playlist.attributes.BANDWIDTH / 1024);
        }
	
        if (seekable && seekable.length > 0) {
            liveEdge = seekable.end(seekable.length-1); // Fine della finestra seekable = punto più vicino al "live"
            delay = liveEdge - currentTime;
        } 
        if(delay<0){
            delay = 0;
        }
        //non è un delay reale sulla produzione del segmento ma sull'ultimo pezzo di video disponibile per il seek
        //nel non live è pari ai secondi alla fine del video
        bufferChart.data.datasets[3].data.push(delay);

        bufferChart.update();
    } catch (error) {
        console.error('Error updating chart:', error);
    }
}

function startUpdating() {
    if (!updateInterval) {
        updateInterval = setInterval(updateChartData, 500);
        updateChartData();
    }
} // setta intervallo campionamento

function stopUpdating() {
    if (updateInterval) {
        clearInterval(updateInterval);
        updateInterval = null;
    }
} //USATO SOLO ALLA FINE PULISCE MEM.

function setupChartEvents(player) {
    // Inizializza il grafico
    initChart();
    
    // Gestione eventi del player
    player.on('waiting', startUpdating);
    player.on('playing', startUpdating);
    player.on('play', startUpdating);
    player.on('seeking', startUpdating);
    player.on('seeked', startUpdating);
    player.on('pause ended', stopUpdating);
    player.on('pause', stopUpdating);


    // GESTIONE TAB
    document.querySelector('button[data-bs-target="#player-stats"]')?.addEventListener('shown.bs.tab', () => {
        if (bufferChart) bufferChart.update();
    });

}


function exportCSV() {
    if (!bufferChart) return;
    
    const labels = bufferChart.data.labels;
    const datasets = bufferChart.data.datasets;
    
    let csvContent = "Tempo,Buffer (s),Bitrate Download (kbps),Bitrate Video (kbps),Delay (s)\n";

    for (let i = 0; i < labels.length; i++) {
        const row = [
            labels[i],
            datasets[0]?.data[i] ?? '',
            datasets[1]?.data[i] ?? '',
            datasets[2]?.data[i] ?? '',
            datasets[3]?.data[i] ?? ''
        ].join(",");
        csvContent += row + "\n";
    }


    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "video_stats.csv";
    link.style.display = "none";
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function reset(){
    if (!bufferChart) return;

    // Svuota le etichette (asse X)
    bufferChart.data.labels = [];

    // Svuota tutti i dataset (asse Y)
    bufferChart.data.datasets.forEach(dataset => {
        dataset.data = [];
    });

    // Aggiorna il grafico per riflettere i cambiamenti
    bufferChart.update();
}

// Esponi la funzione per l'uso esterno
window.setupVideoStats = setupChartEvents;
//CLICK BOTTONI EVENTI
document.getElementById('export-file')?.addEventListener('click', exportCSV);
document.getElementById('reset')?.addEventListener('click', reset);
