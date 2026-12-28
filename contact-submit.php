<?php
declare(strict_types=1);

require_once __DIR__ . '/api/db.php';

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$allowedOrigins = ['http://localhost:5173', 'http://127.0.0.1:5173'];
if (in_array($origin, $allowedOrigins, true)) {
    header('Access-Control-Allow-Origin: ' . $origin);
    header('Access-Control-Allow-Credentials: true');
    header('Vary: Origin');
}
header('Access-Control-Allow-Headers: Content-Type, Accept');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'message' => 'POST is required.']);
    exit;
}

$data = json_decode(file_get_contents('php://input') ?: '', true);
$name = trim((string)($data['name'] ?? ''));
$email = trim((string)($data['email'] ?? ''));
$company = trim((string)($data['company'] ?? ''));
$message = trim((string)($data['message'] ?? ''));

if (mb_strlen($name) < 2 || !filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($message) < 10) {
    http_response_code(400);
    echo json_encode(['ok' => false, 'message' => 'Enter a valid name, email, and message.']);
    exit;
}

try {
    $statement = database()->prepare('INSERT INTO contact_submissions (name, email, company, message) VALUES (?, ?, ?, ?)');
    $statement->execute([$name, $email, $company, $message]);
    echo json_encode(['ok' => true, 'message' => 'Your request has been saved.']);
} catch (Throwable $error) {
    error_log('Contact submission failed: ' . $error->getMessage());
    http_response_code(500);
    echo json_encode(['ok' => false, 'message' => 'Unable to save your request. Check the API and database logs.']);
}
