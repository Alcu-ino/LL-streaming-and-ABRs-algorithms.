#!/bin/bash
DELAY="40ms"
LOSS="0%"
IFACES=$(ip -o link show | awk -F': ' '{print $2}' | grep -v '^lo$' | sed 's/@.*//')

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

run_tc() {
  "$@"
  if [ $? -ne 0 ]; then
    echo "Errore: comando '$*' fallito" >> /home/kasm-user/Desktop/log.txt
  else
    echo "200: comando '$*' RIUSCITO" >> /home/kasm-user/Desktop/log.txt
  fi
}

redirect_banda() {
  for IFACE in $IFACES; do
    run_tc tc qdisc add dev "$IFACE" handle ffff: ingress 2>/dev/null
    run_tc tc filter add dev "$IFACE" parent ffff: protocol ip u32 match u32 0 0 action mirred egress redirect dev ifb0 2>/dev/null
  done
}

limit_banda(){
  local DOWN=$1
  local UP=$2
  run_tc tc qdisc del dev ifb0 root 2>/dev/null
  run_tc tc qdisc add dev ifb0 root handle 1: htb default 1
  run_tc tc class add dev ifb0 parent 1: classid 1:1 htb rate "$DOWN" ceil "$UP" qunatum 1500
  run_tc tc qdisc add dev ifb0 parent 1:1 handle 10: netem delay "$DELAY" loss "$LOSS" qunatum 1500
}

log "=== Avvio script limitatore banda ==="

run_tc modprobe ifb
run_tc ip link add ifb0 type ifb
run_tc ip link set dev ifb0 up
redirect_banda

while true; do

  log "Imposto banda a 5mbit"
  limit_banda "4.5bit" "5.5mbit"
  log "Attesa 30 secondi"
  sleep 30
  log "Imposto banda a 3mbit"
  limit_banda "2.5mbit" "3.5mbit"
  log "Attesa 30 secondi"
  sleep 30
done