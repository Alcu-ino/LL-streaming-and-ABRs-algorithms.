#!/bin/bash

DELAY="55ms"
LOSS="5%"
IFACES=$(ip -o link show | awk -F': ' '{print $2}' | grep -v '^lo$')

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

limit_banda() {
  local RATE="$1"
  log ">>> Imposto banda a $RATE con $DELAY di latenza e $LOSS perdita su: $IFACES"
  for IFACE in $IFACES; do
    log "  -> Interfaccia $IFACE: rimuovo eventuali regole precedenti"
    tc qdisc del dev "$IFACE" root 2>/dev/null
    log "  -> Interfaccia $IFACE: aggiungo root HTB"
    tc qdisc add dev "$IFACE" root handle 1: htb default 10
    log "  -> Interfaccia $IFACE: aggiungo classe htb rate $RATE"
    tc class add dev "$IFACE" parent 1: classid 1:10 htb rate "$RATE"
    log "  -> Interfaccia $IFACE: aggiungo netem delay $DELAY loss $LOSS"
    tc qdisc add dev "$IFACE" parent 1:10 handle 10: netem delay "$DELAY" loss "$LOSS"
    log "  -> Interfaccia $IFACE: regole applicate"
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

