<?php
// upload.php

// Debug: log inizio
error_log("UPLOAD: inizio");

// Esegui senza limiti di tempo
set_time_limit(0);
// Continua anche se il client chiude
ignore_user_abort(true);

// Recupera il nome del file dal fastcgi_param
$filename = $_SERVER['UPLOAD_FILENAME'] ?? null;
if (!$filename) {
    http_response_code(400);
    echo "Missing filename\n";
    error_log("UPLOAD: filename mancante");
    exit;
}

// Sicurezza: prendi solo basename
$basename = basename($filename);

// Directory di destinazione
$uploadDir = __DIR__ . '/';
// Percorso file
$filepath = $uploadDir . $basename;

// Apri stream input
$in = fopen('php://input', 'rb');
if (!$in) {
    http_response_code(500);
    echo "Failed to open php://input\n";
    error_log("UPLOAD: errore apertura php://input");
    exit;
}

stream_set_blocking($in, true);
//debug
$test = fread($in, 1024);
error_log("TEST fread() length: " . strlen($test));

// Scrivi su file temp per evitare file incompleti
$out = fopen($filepath, 'wb');
if (!$out) {
    fclose($in);
    http_response_code(500);
    echo "Failed to open output file\n";
    error_log("UPLOAD: errore apertura file output $tmpFile");
    exit;
}

// Leggi e scrivi a blocchi
while (!feof($in)) {
    $buf = fread($in, 8192);
    if ($buf === false) {
        error_log("UPLOAD: errore fread()");
        break;
    }
    if (strlen($buf) === 0) {
        usleep(50);
        continue;
    }
    if (fwrite($out, $buf) === false) {
        error_log("UPLOAD: errore fwrite()");
        break;
    }
    fflush($out);
}

fclose($in);
fclose($out);

http_response_code(200);
echo "OK\n";
error_log("UPLOAD: completato $basename");

?>