#!/bin/bash
DELAY="55ms"
LOSS="5%"
IFACES=$(ip -o link show | awk -F': ' '{print $2}' | grep -v '^lo$' | sed 's/@.*//')

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

run_tc() {
  "$@"
  if [ $? -ne 0 ]; then
    echo "Errore: comando '$*' fallito" >> /home/kasm-user/Desktop/log.txt
  fi
}

limit_banda() {
  local RATE="$1"
  echo ">>> Imposto banda a $RATE con $DELAY di latenza e $LOSS perdita su: $IFACES" >> /home/kasm-user/Desktop/log.txt
  for IFACE in $IFACES; do
    run_tc tc qdisc del dev "$IFACE" root 2>/dev/null
    echo "  -> Interfaccia $IFACE: aggiungo root HTB" >> /home/kasm-user/Desktop/log.txt
    run_tc tc qdisc add dev "$IFACE" root handle 1: htb default 10
    echo "  -> Interfaccia $IFACE: aggiungo classe htb rate $RATE" >> /home/kasm-user/Desktop/log.txt
    run_tc tc class add dev "$IFACE" parent 1: classid 1:10 htb rate "$RATE"
    echo "  -> Interfaccia $IFACE: aggiungo netem delay $DELAY loss $LOSS" >> /home/kasm-user/Desktop/log.txt
    run_tc tc qdisc add dev "$IFACE" parent 1:10 handle 10: netem delay "$DELAY" loss "$LOSS"
    echo "  -> Interfaccia $IFACE: regole applicate" >> /home/kasm-user/Desktop/log.txt
  done
}

log "=== Avvio script limitatore banda ==="

while true; do
  log "Imposto banda a 5mbit"
  limit_banda "5mbit"
  log "Attesa 30 secondi"
  sleep 30
  log "Imposto banda a 3mbit"
  limit_banda "3mbit"
  log "Attesa 30 secondi"
  sleep 30
done