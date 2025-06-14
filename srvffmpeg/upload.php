<?php
$uploadDir = '/usr/share/nginx/html/';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Nome file passato come parametro POST
    $filename = $_POST['filename'] ?? null;
    if (!$filename) {
        http_response_code(400);
        echo "Errore: manca il parametro filename";
        exit;
    }

    // Legge il corpo raw POST
    $data = file_get_contents('php://input');
    if (!$data) {
        http_response_code(400);
        echo "Errore: nessun dato ricevuto";
        exit;
    }

    $filepath = $uploadDir . basename($filename);
    if (file_put_contents($filepath, $data) !== false) {
        echo "File salvato: " . basename($filename);
    } else {
        http_response_code(500);
        echo "Errore nel salvataggio del file.";
    }
} else {
    echo "Inviare una richiesta POST con il file nel corpo e parametro filename.";
}