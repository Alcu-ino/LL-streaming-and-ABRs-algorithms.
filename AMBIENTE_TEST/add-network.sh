#!/bin/bash
docker network connect ambiente_test_rete_kasm nginx-videojs
docker network inspect ambiente_test_rete_kasm | sed -n '/nginx-videojs/,/}/p'