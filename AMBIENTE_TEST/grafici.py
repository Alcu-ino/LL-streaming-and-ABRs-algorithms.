import pandas as pd
import matplotlib.pyplot as plt
#import os

#print(os.getcwd()) debug per vedere quale è la cartella dell'esecuzione

df = pd.read_csv('./AMBIENTE_TEST/video_stats_elastic.csv')
tempo=df["Tempo"]
bitrateRete=df[" Bitrate Download (kbps)"]
bitrateVideo=df[" Bitrate Video (kbps)"]
delay=df[" Delay (s)"]

plt.plot(tempo, bitrateRete)  # 'legend=False' rimuove la leggenda automatica
plt.xlabel('tempo (s)')
plt.ylabel('bitrate (kbps)')
plt.title('STIMA RETE')
plt.grid(True)
plt.show()

plt.plot(tempo, bitrateVideo)  # 'legend=False' rimuove la leggenda automatica
plt.xlabel('tempo (s)')
plt.ylabel('bitrate (kbps)')
plt.title('QUALITA\' VIDEO')
plt.grid(True)
plt.show()

plt.plot(tempo, delay)  # 'legend=False' rimuove la leggenda automatica
plt.xlabel('tempo (s)')
plt.ylabel('ritardo (s)')
plt.title('DELAY')
plt.grid(True)
plt.show()

plt.plot(tempo, bitrateRete, label='rete')  # 'legend=False' rimuove la leggenda automatica
plt.plot(tempo, bitrateVideo, label='video')
plt.xlabel('tempo (s)')
plt.ylabel('bitrate (kbps)')
plt.title('CONFRONTO')
plt.grid(True)
plt.show()