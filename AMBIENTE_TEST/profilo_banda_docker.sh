#!/bin/bash
PROFILE_TYPE="PROFILE_INTRA_CASCADE"
PROFILE_FILE="/home/kasm-user/Desktop/network_patterns/normal-network-patterns.json"
DELAY="40ms"
LOSS="0%"
IFACES=$(ip -o link show | awk -F': ' '{print $2}' | grep -v '^lo$' | sed 's/@.*//')

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

run_tc() {
  "$@"
  if [ $? -ne 0 ]; then
    log "Errore: comando '$*' fallito"
  else
    log "200: comando '$*' RIUSCITO"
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
  run_tc tc qdisc del dev ifb0 root 2>/dev/null;
  run_tc tc qdisc add dev ifb0 root handle 1: htb default 1
  run_tc tc class add dev ifb0 parent 1: classid 1:1 htb rate "$DOWN" ceil "$UP" quantum 1500
  run_tc tc qdisc add dev ifb0 parent 1:1 handle 10: netem delay "$DELAY" loss "$LOSS" 
}

log "=== Avvio script limitatore banda ==="

run_tc modprobe ifb
run_tc ip link add ifb0 type ifb
run_tc ip link set dev ifb0 up
redirect_banda

while true; do
  jq -c ".\"$PROFILE_TYPE\"[]" "$PROFILE_FILE" | while read -r STEP; do
    SPEED=$(echo "$STEP" | jq -r '.speed')
    DURATION=$(echo "$STEP" | jq -r '.duration')
    log "Imposto banda a ${SPEED}mbit per $DURATION secondi"
    limit_banda "${SPEED}mbit" "${SPEED}mbit"

    log "Attesa $DURATION secondi"
    sleep $DURATION
  done
done