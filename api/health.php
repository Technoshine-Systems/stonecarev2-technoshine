<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

try {
    database()->query('SELECT 1');
    http_response_code(200);
    echo json_encode(['ok' => true, 'database' => 'connected']);
} catch (Throwable $error) {
    error_log('Local database health check failed: ' . $error->getMessage());
    http_response_code(503);
    echo json_encode([
        'ok' => false,
        'message' => 'Database connection failed. Check the local PHP and MySQL configuration.',
    ]);
}
