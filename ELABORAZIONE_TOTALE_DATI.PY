import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

bitrateReteI = []
bitrateVideoI = []
delayI = []
bufferI = []
sigmabitrateReteI = []
sigmabitrateVideoI = []
sigmadelayI = []
sigmabufferI = []

bitrateReteII = []
bitrateVideoII = []
delayII = []
bufferII = []
sigmabitrateReteII = []
sigmabitrateVideoII = []
sigmadelayII = []
sigmabufferII = []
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
        fig, axs = plt.subplots(5, 2, figsize=(14, 12))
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

        sigmaRete1 = np.std(bitrateRete1)
        sigmaVideo1 = np.std(bitrateVideo1)
        sigmaDelay1 = np.std(delay1)
        sigmaBuffer1 = np.std(buffer1)

        print("Media banda stimata: ", mediaRete1)
        print("Media livello riproduzione: ", mediaVideo1)
        print("Media delay: ", mediaDelay1)
        print("Media buffer: ", mediaBuffer1)

        print("sigma banda: ", sigmaRete1)
        print("sigma video: ", sigmaVideo1)
        print("sigma delay: ", sigmaDelay1)
        print("sigma buffer: ", sigmaBuffer1)


        print("DYNAMIC")
        mediaRete2 = np.mean(bitrateRete2)
        mediaVideo2 = np.mean(bitrateVideo2)
        mediaDelay2 = np.mean(delay2)
        mediaBuffer2 = np.mean(buffer2)

        sigmaRete2 = np.std(bitrateRete2)
        sigmaVideo2 = np.std(bitrateVideo2)
        sigmaDelay2 = np.std(delay2)
        sigmaBuffer2 = np.std(buffer2)

        print("Media banda stimata: ", mediaRete2)
        print("Media livello riproduzione: ", mediaVideo2)
        print("Media delay: ", mediaDelay2)
        print("Media buffer: ", mediaBuffer2)

        print("sigma banda: ", sigmaRete2)
        print("sigma video: ", sigmaVideo2)
        print("sigma delay: ", sigmaDelay2)
        print("sigma buffer: ", sigmaBuffer2)
        
        with open('reportDispersione.txt', 'a') as f:
            f.write(i+"\n")
            
            f.write("DYNAMIC\n")
            f.write("Media banda stimata: "+str(mediaRete2)+"\n") 
            bitrateReteII.append(mediaRete2)
            f.write("Media livello riproduzione: "+str(mediaVideo2)+"\n")
            bitrateVideoII.append(mediaVideo2)
            f.write("Media delay: "+str(mediaDelay2)+"\n")
            delayII.append(mediaDelay2)
            f.write("Media buffer: "+str(mediaBuffer2)+"\n")
            bufferII.append(mediaBuffer2)
            
            f.write("sigma banda: "+str(sigmaRete2)+"\n")
            sigmabitrateReteII.append(mediaRete2)
            f.write("sigma video: "+str(sigmaVideo2)+"\n")
            sigmabitrateVideoII.append(mediaVideo2)
            f.write("sigma delay: "+str(sigmaDelay2)+"\n")
            sigmadelayII.append(mediaDelay2)        
            f.write("sigma buffer: "+str(sigmaBuffer2)+"\n")
            sigmabufferII.append(mediaBuffer2)


            f.write("ELASTIC\n")
            f.write("Media banda stimata: "+str(mediaRete1)+"\n")
            bitrateReteI.append(mediaRete1)
            f.write("Media livello riproduzione: "+str(mediaVideo1)+"\n")
            bitrateVideoI.append(mediaVideo1)
            f.write("Media delay: "+str(mediaDelay1)+"\n")
            delayI.append(mediaDelay1)
            f.write("Media buffer: "+str(mediaBuffer1)+"\n")
            bufferI.append(mediaBuffer1)
            
            f.write("sigma banda: "+str(sigmaRete1)+"\n")
            sigmabitrateReteI.append(mediaRete1)
            f.write("sigma video: "+str(sigmaVideo1)+"\n")
            sigmabitrateVideoI.append(mediaVideo1)
            f.write("sigma delay: "+str(sigmaDelay1)+"\n")
            sigmadelayI.append(mediaDelay1)
            f.write("sigma buffer: "+str(sigmaBuffer1)+"\n")
            sigmabufferI.append(mediaBuffer1)
            f.close()

test = ["CASCADE fn", "FAST JITTERS fn", "INTRA CASCADE fn", "SLOW JITTERS fn", "SPIKE fn", "CASCADE","FAST JITTERS","INTRA CASCADE","SLOW JITTERS","SPIKE"]

# Conversione in array numpy
bitrateReteI = np.array(bitrateReteI)
bitrateVideoI = np.array(bitrateVideoI)
delayI = np.array(delayI)
bufferI = np.array(bufferI)

sigmabitrateReteI = np.array(sigmabitrateReteI)
sigmabitrateVideoI = np.array(sigmabitrateVideoI)
sigmadelayI = np.array(sigmadelayI)
sigmabufferI = np.array(sigmabufferI)

bitrateReteII = np.array(bitrateReteII)
bitrateVideoII = np.array(bitrateVideoII)
delayII = np.array(delayII)
bufferII = np.array(bufferII)

sigmabitrateReteII = np.array(sigmabitrateReteII)
sigmabitrateVideoII = np.array(sigmabitrateVideoII)
sigmadelayII = np.array(sigmadelayII)
sigmabufferII = np.array(sigmabufferII)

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
plot_metric(axs[0], bitrateReteI, sigmabitrateReteI, bitrateReteII, sigmabitrateReteII, "Bitrate Rete")
plot_metric(axs[1], bitrateVideoI, sigmabitrateVideoI, bitrateVideoII, sigmabitrateVideoII, "Bitrate Video")
plot_metric(axs[2], delayI, sigmadelayI, delayII, sigmadelayII, "Delay")
plot_metric(axs[3], bufferI, sigmabufferI, bufferII, sigmabufferII, "Buffer")

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()
