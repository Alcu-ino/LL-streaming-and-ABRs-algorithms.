let SRR = 0;
let previousBufferedEnd = null;

export function updateSRR(currentBufferedEnd) {
  if (previousBufferedEnd === null) {
    previousBufferedEnd = currentBufferedEnd;
    return;
  }

  const delta = Math.abs(currentBufferedEnd - previousBufferedEnd);
  SRR = 0.2 * SRR + 0.8 * delta;

  previousBufferedEnd = currentBufferedEnd;
  console.log('SRR aggiornato:', SRR);
}

export function getSRR() {
  return SRR;
}

export function monitorBufferSRR(player) {
  let lastBufferedEnd = null;

  function checkBuffer() {
    try {
      const buffered = player.buffered();
      if (buffered && buffered.length > 0) {
        const currentBufferedEnd = buffered.end(buffered.length - 1);
        if (lastBufferedEnd === null || currentBufferedEnd !== lastBufferedEnd) {
          console.log('Buffer cambiato:', lastBufferedEnd, '→', currentBufferedEnd);
          updateSRR(currentBufferedEnd);
          lastBufferedEnd = currentBufferedEnd;
        }
      } else {
        console.log('Nessun buffer disponibile');
      }
    } catch (err) {
      console.error('Errore monitor SRR:', err);
    }

    setTimeout(checkBuffer, 200);
  }

  checkBuffer();
}