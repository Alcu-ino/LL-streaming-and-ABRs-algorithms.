import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


# ---------- ELASTIC ----------
df1 = pd.read_csv('./AMBIENTE_TEST/video_stats_elastic 2.csv')
bitrateRete1 = df1[" Bitrate Download (kbps)"]
bitrateVideo1 = df1[" Bitrate Video (kbps)"]
delay1 = df1[" Delay (s)"]

# ---------- DYNAMIC ----------
df2 = pd.read_csv('./AMBIENTE_TEST/video_stats_dynamic 2.csv')
bitrateRete2 = df2[" Bitrate Download (kbps)"]
bitrateVideo2 = df2[" Bitrate Video (kbps)"]
delay2 = df2[" Delay (s)"]
#---------- LETTURA TEMPI E TRASLAZIONE ----------
tempo1 = df1["Tempo"] - df1["Tempo"].iloc[0]
tempo2 = df2["Tempo"] - df2["Tempo"].iloc[0]

# ---------- CREATE SUBPLOTS ----------
fig, axs = plt.subplots(4, 2, figsize=(14, 12))
fig.suptitle('Analisi Video - Elastic vs Dynamic', fontsize=16)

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

axs[2, 0].plot(tempo1, delay1)
axs[2, 0].set_title("DELAY ELASTIC")
axs[2, 0].set_xlabel('tempo (s)')
axs[2, 0].set_ylabel('ritardo (s)')
axs[2, 0].grid(True)

axs[3, 0].plot(tempo1, bitrateRete1, label='rete')
axs[3, 0].plot(tempo1, bitrateVideo1, label='video')
axs[3, 0].set_title("CONFRONTO ELASTIC")
axs[3, 0].set_xlabel('tempo (s)')
axs[3, 0].set_ylabel('bitrate (kbps)')
axs[3, 0].legend()
axs[3, 0].grid(True)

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

axs[2, 1].plot(tempo2, delay2)
axs[2, 1].set_title("DELAY DYNAMIC")
axs[2, 1].set_xlabel('tempo (s)')
axs[2, 1].set_ylabel('ritardo (s)')
axs[2, 1].grid(True)

axs[3, 1].plot(tempo2, bitrateRete2, label='rete')
axs[3, 1].plot(tempo2, bitrateVideo2, label='video')
axs[3, 1].set_title("CONFRONTO DYNAMIC")
axs[3, 1].set_xlabel('tempo (s)')
axs[3, 1].set_ylabel('bitrate (kbps)')
axs[3, 1].legend()
axs[3, 1].grid(True)

# ---------- LAYOUT ----------
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()

print(np.mean(bitrateRete1), np.mean(bitrateRete2))