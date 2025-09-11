import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

#Numpy array (conversione dopo)
bitrateReteI = []
bitrateVideoI = []
delayI = []
bufferI = []
AmplitudeBitrateReteI = []
AmplitudeBitrateVideoI = []
AmplitudeDelayI = []
AmplitudeBufferI = []

bitrateReteII = []
bitrateVideoII = []
delayII = []
bufferII = []
AmplitudeBitrateReteII = []
AmplitudeBitrateVideoII = []
AmplitudeDelayII = []
AmplitudeBufferII = []
###
#DISPLAY GRAFICI PROFILI
dir = sorted(os.listdir("./AMBIENTE_TEST/datiChrome1/"))
for j in dir:
    files = sorted(os.listdir("./AMBIENTE_TEST/datiChrome1/"+j))
    for i in files:
    # ---------- ELASTIC ----------
        file1 = './AMBIENTE_TEST/datiChrome2/'+j+'/'+i
        df1 = pd.read_csv(file1)
        bitrateRete1 = df1[" Bitrate Download (kbps)"]
        bitrateVideo1 = df1[" Bitrate Video (kbps)"]
        delay1 = df1[" Delay (s)"]
        buffer1 = df1[" Buffer(s)"]

        # ---------- DYNAMIC ----------
        file2 = './AMBIENTE_TEST/datiChrome1/'+j+'/'+i
        df2 = pd.read_csv(file2)
        bitrateRete2 = df2[" Bitrate Download (kbps)"]
        bitrateVideo2 = df2[" Bitrate Video (kbps)"]
        delay2 = df2[" Delay (s)"]
        buffer2 = df2[" Buffer(s)"]
        #---------- LETTURA TEMPI E TRASLAZIONE ----------
        tempo1 = df1["Tempo"] - df1["Tempo"].iloc[0]
        tempo2 = df2["Tempo"] - df2["Tempo"].iloc[0]
        #---------- PULIZIA DATI con z-score robusto (quante dev std distante) ----------> avevo troppa dispersione per regole gaussiane
        medianaRete1 = np.median(bitrateRete1)
        madRete1 = np.median(np.abs(bitrateRete1 - medianaRete1))
        medianaRete2 = np.median(bitrateRete2)
        madRete2 = np.median(np.abs(bitrateRete2 - medianaRete2))
        # Z-score robusto
        z_score1 = 0.6745 * (bitrateRete1 - medianaRete1) / madRete1
        z_score2 = 0.6745 * (bitrateRete2 - medianaRete2) / madRete2
        # Trova outlier con soglia > 3.5
        outlier1 = np.abs(z_score1) > 3.5
        outlier2 = np.abs(z_score2) > 3.5

        bitrateRete1 = bitrateRete1[~outlier1]
        bitrateVideo1 = bitrateVideo1[~outlier1]
        delay1 = delay1[~outlier1]
        tempo1 = tempo1[~outlier1]
        buffer1 = buffer1[~outlier1]

        bitrateRete2 = bitrateRete2[~outlier2]
        bitrateVideo2 = bitrateVideo2[~outlier2]
        delay2 = delay2[~outlier2]
        tempo2 = tempo2[~outlier2]
        buffer2 = buffer2[~outlier2]
        # ---------- CREATE SUBPLOTS ----------
        fig, axs = plt.subplots(5, 2, figsize=(14, 12), sharey="row")
        fig.suptitle('Analisi Video - Elastic vs Dynamic'+" "+(i[12:]), fontsize=16)


        # --- ELASTIC ---
        axs[0, 0].plot(tempo1, bitrateRete1)
        axs[0, 0].set_title('STIMA RETE ELASTIC')
        axs[0, 0].set_xlabel('tempo (s)')
        axs[0, 0].set_ylabel('bitrate (kbps)')
        axs[0, 0].grid(True)

        axs[1, 0].plot(tempo1, bitrateVideo1)
        axs[1, 0].set_title("QUALITA' VIDEO ELASTIC")
        axs[1, 0].set_xlabel('tempo (s)')
        axs[1, 0].set_ylabel('bitrate (kbps)')
        axs[1, 0].grid(True)

        axs[2, 0].plot(tempo1, buffer1)
        axs[2, 0].set_title("BUFFER ELASTIC")
        axs[2, 0].set_xlabel('tempo (s)')
        axs[2, 0].set_ylabel('Buffer (s)')
        axs[2, 0].grid(True)


        axs[3, 0].plot(tempo1, delay1)
        axs[3, 0].set_title("DELAY ELASTIC")
        axs[3, 0].set_xlabel('tempo (s)')
        axs[3, 0].set_ylabel('ritardo (s)')
        axs[3, 0].grid(True)

        axs[4, 0].plot(tempo1, bitrateRete1, label='rete')
        axs[4, 0].plot(tempo1, bitrateVideo1, label='video')
        axs[4, 0].set_title("CONFRONTO ELASTIC")
        axs[4, 0].set_xlabel('tempo (s)')
        axs[4, 0].set_ylabel('bitrate (kbps)')
        axs[4, 0].legend()
        axs[4, 0].grid(True)

        # --- DYNAMIC ---
        axs[0, 1].plot(tempo2, bitrateRete2)
        axs[0, 1].set_title('STIMA RETE DYNAMIC')
        axs[0, 1].set_xlabel('tempo (s)')
        axs[0, 1].set_ylabel('bitrate (kbps)')
        axs[0, 1].grid(True)

        axs[1, 1].plot(tempo2, bitrateVideo2)
        axs[1, 1].set_title("QUALITA' VIDEO DYNAMIC")
        axs[1, 1].set_xlabel('tempo (s)')
        axs[1, 1].set_ylabel('bitrate (kbps)')
        axs[1, 1].grid(True)

        axs[2, 1].plot(tempo2, buffer2)
        axs[2, 1].set_title("BUFFER DYNAMIC")
        axs[2, 1].set_xlabel('tempo (s)')
        axs[2, 1].set_ylabel('Buffer (s)')
        axs[2, 1].grid(True)

        axs[3, 1].plot(tempo2, delay2)
        axs[3, 1].set_title("DELAY DYNAMIC")
        axs[3, 1].set_xlabel('tempo (s)')
        axs[3, 1].set_ylabel('ritardo (s)')
        axs[3, 1].grid(True)

        axs[4, 1].plot(tempo2, bitrateRete2, label='rete')
        axs[4, 1].plot(tempo2, bitrateVideo2, label='video')
        axs[4, 1].set_title("CONFRONTO DYNAMIC")
        axs[4, 1].set_xlabel('tempo (s)')
        axs[4, 1].set_ylabel('bitrate (kbps)')
        axs[4, 1].legend()
        axs[4, 1].grid(True)

        # ---------- LAYOUT ----------
        plt.tight_layout(rect=[0, 0.03, 1, 0.95])
        plt.show()

        print("ELASTIC")
        mediaRete1 = np.mean(bitrateRete1)
        mediaVideo1 = np.mean(bitrateVideo1)
        mediaDelay1 = np.mean(delay1)
        mediaBuffer1 = np.mean(buffer1)
        
        UpperAmplitudeRete1 = np.max(bitrateRete1)-medianaRete1
        LowerAmplitudeRete1 = medianaRete1 - np.min(bitrateRete1)
        UpperAmplitudeVideo1 = np.max(bitrateVideo1)-mediaVideo1
        LowerAmplitudeVideo1 = mediaVideo1-np.min(bitrateVideo1)
        UpperAmplitudeDelay1 = np.max(delay1)-mediaDelay1
        LowerAmplitudeDelay1 = mediaDelay1-np.min(delay1)
        UpperAmplitudeBuffer1 = np.max(buffer1) - mediaBuffer1
        LowerAmplitudeBuffer1 = mediaBuffer1- np.min(buffer1)
        
        print("Media banda stimata: ", mediaRete1)
        print("Media livello riproduzione: ", mediaVideo1)
        print("Media delay: ", mediaDelay1)
        print("Media buffer: ", mediaBuffer1)

        print("DYNAMIC")
        mediaRete2 = np.mean(bitrateRete2)
        mediaVideo2 = np.mean(bitrateVideo2)
        mediaDelay2 = np.mean(delay2)
        mediaBuffer2 = np.mean(buffer2)
        
        UpperAmplitudeRete2 = np.max(bitrateRete2)-medianaRete2
        LowerAmplitudeRete2 = medianaRete2 - np.min(bitrateRete2)
        UpperAmplitudeVideo2 = np.max(bitrateVideo2)-mediaVideo2
        LowerAmplitudeVideo2 = mediaVideo2-np.min(bitrateVideo2)
        UpperAmplitudeDelay2 = np.max(delay2)-mediaDelay2
        LowerAmplitudeDelay2 = mediaDelay2-np.min(delay2)
        UpperAmplitudeBuffer2 = np.max(buffer2) - mediaBuffer2
        LowerAmplitudeBuffer2 = mediaBuffer2 - np.min(buffer2)

        print("Media banda stimata: ", mediaRete2)
        print("Media livello riproduzione: ", mediaVideo2)
        print("Media delay: ", mediaDelay2)
        print("Media buffer: ", mediaBuffer2)
        

        bitrateReteI.append(mediaRete1)
        bitrateVideoI.append(mediaVideo1)
        delayI.append(mediaDelay1)
        bufferI.append(mediaBuffer1) 
        AmplitudeBitrateReteI.append([LowerAmplitudeRete1,UpperAmplitudeRete1])
        AmplitudeBitrateVideoI.append([LowerAmplitudeVideo1,UpperAmplitudeVideo1])
        AmplitudeDelayI.append([LowerAmplitudeDelay1,UpperAmplitudeDelay1])
        AmplitudeBufferI.append([LowerAmplitudeBuffer1,UpperAmplitudeBuffer1])

        bitrateReteII.append(mediaRete2)
        bitrateVideoII.append(mediaVideo2)
        delayII.append(mediaDelay2)
        bufferII.append(mediaBuffer2)
        AmplitudeBitrateReteII.append([LowerAmplitudeRete2,UpperAmplitudeRete2])
        AmplitudeBitrateVideoII.append([LowerAmplitudeVideo2,UpperAmplitudeVideo2])
        AmplitudeDelayII.append([LowerAmplitudeDelay2,UpperAmplitudeDelay2])
        AmplitudeBufferII.append([LowerAmplitudeBuffer2,UpperAmplitudeBuffer2])

test = ["CASCADE fn", "FAST JITTERS fn", "INTRA CASCADE fn", "SLOW JITTERS fn", "SPIKE fn", "CASCADE","FAST JITTERS","INTRA CASCADE","SLOW JITTERS","SPIKE"]

# Conversione in array numpy
bitrateReteI = np.array(bitrateReteI)
bitrateVideoI = np.array(bitrateVideoI)
delayI = np.array(delayI)
bufferI = np.array(bufferI)
AmplitudeBitrateReteI = np.array(AmplitudeBitrateReteI)
AmplitudeBitrateVideoI = np.array(AmplitudeBitrateVideoI)
AmplitudeDelayI = np.array(AmplitudeDelayI)
AmplitudeBufferI = np.array(AmplitudeBufferI)

bitrateReteII = np.array(bitrateReteII)
bitrateVideoII = np.array(bitrateVideoII)
delayII = np.array(delayII)
bufferII = np.array(bufferII)
AmplitudeBitrateReteII = np.array(AmplitudeBitrateReteII)
AmplitudeBitrateVideoII = np.array(AmplitudeBitrateVideoII)
AmplitudeDelayII = np.array(AmplitudeDelayII)
AmplitudeBufferII = np.array(AmplitudeBufferII)

# Layout
fig, axs = plt.subplots(4, 1, figsize=(14, 12))
fig.suptitle('Analisi Video - Elastic vs Dynamic - Punti con dispersioni dei test', fontsize=16)

# Funzione per scatter con barre d'errore
def plot_metric(ax, valori_I, errori_I, valori_II, errori_II, title):
    x = np.arange(len(valori_I))
    ax.errorbar(x - 0.1, valori_I, yerr=errori_I, fmt='o', capsize=4, label="ELASTIC", color='tab:blue')
    ax.errorbar(x + 0.1, valori_II, yerr=errori_II, fmt='o', capsize=4, label="DYNAMIC", color='tab:red')
    ax.set_xticks([0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
    ax.set_xticklabels(test)

    ax.set_title(title)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.7)

# Disegno le 4 metriche
plot_metric(axs[0], bitrateReteI, AmplitudeBitrateReteI.T, bitrateReteII, AmplitudeBitrateReteII.T, "Bitrate Rete")
plot_metric(axs[1], bitrateVideoI, AmplitudeBitrateVideoI.T, bitrateVideoII, AmplitudeBitrateVideoII.T, "Bitrate Video")
plot_metric(axs[2], delayI, AmplitudeDelayI.T, delayII, AmplitudeDelayII.T, "Delay")
plot_metric(axs[3], bufferI, AmplitudeBufferI.T, bufferII, AmplitudeBufferII.T, "Buffer")

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()