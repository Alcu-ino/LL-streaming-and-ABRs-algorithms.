<?php
// upload.php
// // Recupera il nome file da Nginx tramite fastcgi_param
$filename = $_SERVER['UPLOAD_FILENAME'] ?? null;
if (!$filename) {
    http_response_code(400);
    echo "Nessun nome file specificato\n";
    exit;
}
// Sicurezza: rimuovi eventuali percorsi
$basename = basename($filename);

// Directory di upload
$uploadDir = __DIR__ . '/';
if (!is_dir($uploadDir)) {
    // Crea la cartella se non esiste
    if (!mkdir($uploadDir, 0755, true)) {
        http_response_code(500);
        echo "Errore creazione directory upload\n";
        exit;
    }
}

// Percorso completo del file da scrivere
$filepath = $uploadDir . $basename;

// Apri gli stream per leggere e scrivere a blocchi
$in = fopen('php://input', 'rb');
if (!$in) {
    http_response_code(500);
    error_log("Impossibile aprire php://input\n");
    exit;
}
$out = fopen($filepath, 'wb');
if (!$out) {
    http_response_code(500);
    error_log("Impossibile aprire file in scrittura: $filepath\n");
    fclose($in);
    exit;
}

// Legge e scrive a blocchi per efficienza e per non saturare memoria
while (!feof($in)) {
    $buf = fread($in, 8192);
    if ($buf === false) break;
    fwrite($out, $buf);
}
fclose($in);
fclose($out);

// Se è manifest .mpd, potresti voler post-processare (es. sostituire URL interni),
// ma se serve solo salvarlo così com’è, va bene.

// Rispondi subito con 200
http_response_code(200);
error_log("OK: $basename salvato.\n");
?>