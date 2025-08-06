#!/bin/bash
docker network connect ambiente_test_rete_kasm videojs-ll-metrics-nginx-videojs-1
docker network inspect ambiente_test_rete_kasm | sed -n '/videojs-ll-metrics-nginx-videojs-1/,/}/p'