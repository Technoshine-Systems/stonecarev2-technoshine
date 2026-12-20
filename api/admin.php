<?php
declare(strict_types=1);

require_once __DIR__ . '/db.php';

$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
$allowedOrigins = ['http://localhost:5173', 'http://127.0.0.1:5173'];
if (in_array($origin, $allowedOrigins, true)) {
    header('Access-Control-Allow-Origin: ' . $origin);
    header('Access-Control-Allow-Credentials: true');
    header('Vary: Origin');
}
header('Access-Control-Allow-Headers: Content-Type');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

session_set_cookie_params([
    'lifetime' => 0,
    'path' => '/',
    'httponly' => true,
    'samesite' => 'Lax',
]);
session_start();

function respond(array $payload, int $status = 200): never
{
    http_response_code($status);
    echo json_encode($payload, JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}

function requestData(): array
{
    $data = json_decode(file_get_contents('php://input') ?: '', true);
    return is_array($data) ? $data : [];
}

function requireAdmin(): array
{
    if (empty($_SESSION['admin'])) {
        respond(['ok' => false, 'message' => 'Authentication required.'], 401);
    }

    return $_SESSION['admin'];
}

function timestampValue(?string $value): ?string
{
    if (!$value) {
        return null;
    }
    $timestamp = strtotime($value);
    return $timestamp === false ? null : date('Y-m-d H:i:s', $timestamp);
}

function employeeRecord(array $row): array
{
    return [
        'id' => $row['employee_id'],
        'employeeId' => $row['employee_id'],
        'name' => $row['name'],
        'position' => $row['position'],
        'department' => $row['department'],
        'orgGroup' => $row['org_group'],
        'reportsTo' => $row['reports_to_employee_id'] ?? '',
        'photoUrl' => $row['photo_url'] ?? '',
        'isPublished' => $row['status'] === 'active',
        'deletedAt' => $row['deleted_at'],
    ];
}

function contentRecords(): array
{
    $rows = database()->query('SELECT section_key, title, body_text, updated_at FROM content_sections ORDER BY id')->fetchAll();
    return array_map(static fn(array $row): array => [
        'id' => $row['section_key'],
        'key' => $row['section_key'],
        'title' => $row['title'],
        'body' => $row['body_text'] ?? '',
        'updatedAt' => date(DATE_ATOM, strtotime($row['updated_at'])),
    ], $rows);
}

function serviceRecords(): array
{
    $services = database()->query('SELECT slug, title, summary, hero_image_url, updated_at FROM service_pages ORDER BY title')->fetchAll();
    $imageQuery = database()->prepare('SELECT id, image_url, alt_text, caption, sort_order FROM service_images WHERE service_slug = ? ORDER BY sort_order');
    return array_map(static function (array $service) use ($imageQuery): array {
        $imageQuery->execute([$service['slug']]);
        $images = array_map(static fn(array $image): array => [
            'id' => (string)$image['id'],
            'imageUrl' => $image['image_url'],
            'altText' => $image['alt_text'],
            'caption' => $image['caption'],
            'sortOrder' => (int)$image['sort_order'],
        ], $imageQuery->fetchAll());
        return [
            'id' => $service['slug'],
            'slug' => $service['slug'],
            'title' => $service['title'],
            'summary' => $service['summary'],
            'heroImageUrl' => $service['hero_image_url'],
            'images' => $images,
            'updatedAt' => date(DATE_ATOM, strtotime($service['updated_at'])),
        ];
    }, $services);
}

function rowsAsRecords(string $table, string $where = ''): array
{
    $rows = database()->query("SELECT * FROM {$table} {$where}")->fetchAll();
    return array_map(static function (array $row) use ($table): array {
        $base = [
            'id' => $row['id'],
            'sortOrder' => (int)$row['sort_order'],
            'isPublished' => (bool)$row['is_published'],
            'createdAt' => date(DATE_ATOM, strtotime($row['created_at'])),
            'updatedAt' => date(DATE_ATOM, strtotime($row['updated_at'])),
        ];
        if ($table === 'social_reels') {
            return $base + ['title' => $row['title'], 'href' => $row['href']];
        }
        if ($table === 'gallery_images') {
            return $base + [
                'title' => $row['title'],
                'location' => $row['location'],
                'imageUrl' => $row['image_url'],
                'altText' => $row['alt_text'],
                'isFeatured' => (bool)$row['is_featured'],
                'isHero' => (bool)$row['is_hero'],
            ];
        }
        return $base + [
            'quote' => $row['quote_text'],
            'clientName' => $row['client_name'],
            'rating' => (int)$row['rating'],
        ];
    }, $rows);
}

function saveImageUpload(string $folder, string $field = 'image'): string
{
    requireAdmin();
    $file = $_FILES[$field] ?? null;
    if (!$file || $file['error'] !== UPLOAD_ERR_OK || $file['size'] > 10 * 1024 * 1024) {
        respond(['ok' => false, 'message' => 'Choose an image smaller than 10 MB.'], 400);
    }
    $image = @getimagesize($file['tmp_name']);
    $extensions = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
    $mime = $image['mime'] ?? '';
    if (!$image || !isset($extensions[$mime])) {
        respond(['ok' => false, 'message' => 'Only JPG, PNG, and WebP images are supported.'], 400);
    }
    $directory = dirname(__DIR__) . '/public/uploads/' . $folder;
    if (!is_dir($directory) && !mkdir($directory, 0755, true) && !is_dir($directory)) {
        respond(['ok' => false, 'message' => 'Unable to create the image upload directory.'], 500);
    }
    $filename = bin2hex(random_bytes(16)) . '.' . $extensions[$mime];
    if (!move_uploaded_file($file['tmp_name'], $directory . '/' . $filename)) {
        respond(['ok' => false, 'message' => 'Unable to save the uploaded image.'], 500);
    }
    return 'uploads/' . $folder . '/' . $filename;
}

$db = null;
try {
    $db = database();
    $action = $_GET['action'] ?? '';
    $input = requestData();

    if ($action === 'me') {
        respond(['ok' => true, 'session' => $_SESSION['admin'] ?? null]);
    }
    if ($action === 'login') {
        $email = strtolower(trim((string)($input['email'] ?? '')));
        $statement = $db->prepare('SELECT email, password_hash, role FROM users WHERE email = ? LIMIT 1');
        $statement->execute([$email]);
        $user = $statement->fetch();
        if (!$user || !password_verify((string)($input['password'] ?? ''), $user['password_hash'])) {
            respond(['ok' => false, 'message' => 'Email or password is incorrect.'], 401);
        }
        session_regenerate_id(true);
        $session = [
            'email' => $user['email'],
            'role' => $user['role'],
            'remember' => (bool)($input['remember'] ?? false),
            'createdAt' => date(DATE_ATOM),
        ];
        $_SESSION['admin'] = $session;
        respond(['ok' => true, 'session' => $session]);
    }
    if ($action === 'logout') {
        $_SESSION = [];
        session_destroy();
        respond(['ok' => true]);
    }
    if ($action === 'visitors.track') {
        $visitor = substr((string)($input['visitorId'] ?? ''), 0, 80);
        $visit = substr((string)($input['visitId'] ?? ''), 0, 80);
        $path = substr((string)($input['path'] ?? '/'), 0, 500);
        $event = ($input['eventType'] ?? '') === 'page_view' ? 'page_view' : 'heartbeat';
        $device = in_array($input['deviceType'] ?? '', ['desktop', 'mobile', 'tablet'], true)
            ? $input['deviceType'] : 'unknown';
        if ($visitor === '' || $visit === '') {
            respond(['ok' => false, 'message' => 'Visitor and visit identifiers are required.'], 400);
        }
        $hash = hash('sha256', $_SERVER['HTTP_USER_AGENT'] ?? '');
        $db->prepare('INSERT INTO visitor_sessions (visitor_id, last_path, user_agent_hash) VALUES (?, ?, ?) ON DUPLICATE KEY UPDATE last_path = VALUES(last_path), last_seen_at = CURRENT_TIMESTAMP')
            ->execute([$visitor, $path, $hash]);
        $db->prepare('INSERT INTO visitor_events (visitor_id, visit_id, event_type, path, device_type, user_agent_hash) VALUES (?, ?, ?, ?, ?, ?)')
            ->execute([$visitor, $visit, $event, $path, $device, $hash]);
        respond(['ok' => true]);
    }

    $publicActions = [
        'employees.public',
        'content.public',
        'services',
        'reels.public',
        'gallery.public',
        'testimonials.public',
        'help-products.public',
    ];
    if (!in_array($action, $publicActions, true)) {
        requireAdmin();
    }

    switch ($action) {
        case 'employees':
        case 'employees.public':
            $where = $action === 'employees.public' ? "WHERE status = 'active' AND deleted_at IS NULL" : '';
            $rows = $db->query("SELECT * FROM employees {$where} ORDER BY department, name")->fetchAll();
            respond(['ok' => true, 'employees' => array_map('employeeRecord', $rows)]);
        case 'employees.save':
            $employeeId = trim((string)($input['employeeId'] ?? $input['id'] ?? ''));
            if ($employeeId === '') respond(['ok' => false, 'message' => 'Employee ID is required.'], 400);
            $statement = $db->prepare('INSERT INTO employees (employee_id, name, position, department, org_group, reports_to_employee_id, photo_url, status, deleted_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE name=VALUES(name), position=VALUES(position), department=VALUES(department), org_group=VALUES(org_group), reports_to_employee_id=VALUES(reports_to_employee_id), photo_url=VALUES(photo_url), status=VALUES(status), deleted_at=VALUES(deleted_at)');
            $group = in_array($input['orgGroup'] ?? '', ['board', 'leadership', 'dept', 'staff'], true) ? $input['orgGroup'] : 'staff';
            $statement->execute([
                $employeeId, trim((string)($input['name'] ?? '')), trim((string)($input['position'] ?? '')),
                trim((string)($input['department'] ?? '')), $group, ($input['reportsTo'] ?? '') ?: null,
                (string)($input['photoUrl'] ?? ''), !empty($input['isPublished']) ? 'active' : 'inactive',
                timestampValue($input['deletedAt'] ?? null),
            ]);
            respond(['ok' => true]);
        case 'employees.delete':
            $db->prepare("UPDATE employees SET status='inactive', deleted_at=CURRENT_TIMESTAMP WHERE employee_id=?")
                ->execute([(string)($input['employeeId'] ?? $input['id'] ?? '')]);
            respond(['ok' => true]);
        case 'content':
        case 'content.public':
            respond(['ok' => true, 'sections' => contentRecords()]);
        case 'content.save':
            $save = $db->prepare('INSERT INTO content_sections (section_key, title, body_text) VALUES (?, ?, ?) ON DUPLICATE KEY UPDATE title=VALUES(title), body_text=VALUES(body_text)');
            foreach (($input['sections'] ?? []) as $section) {
                if (!is_array($section) || empty($section['key'])) continue;
                $save->execute([(string)$section['key'], (string)($section['title'] ?? ''), (string)($section['body'] ?? '')]);
            }
            respond(['ok' => true]);
        case 'services':
            respond(['ok' => true, 'services' => serviceRecords()]);
        case 'services.save':
            $db->beginTransaction();
            $serviceSave = $db->prepare('INSERT INTO service_pages (slug, title, summary, hero_image_url) VALUES (?, ?, ?, ?) ON DUPLICATE KEY UPDATE title=VALUES(title), summary=VALUES(summary), hero_image_url=VALUES(hero_image_url)');
            $deleteImages = $db->prepare('DELETE FROM service_images WHERE service_slug=?');
            $imageSave = $db->prepare('INSERT INTO service_images (service_slug, image_url, alt_text, caption, sort_order) VALUES (?, ?, ?, ?, ?)');
            foreach (($input['services'] ?? []) as $service) {
                if (!is_array($service) || empty($service['slug'])) continue;
                $slug = (string)$service['slug'];
                $serviceSave->execute([$slug, (string)($service['title'] ?? ''), (string)($service['summary'] ?? ''), (string)($service['heroImageUrl'] ?? '')]);
                $deleteImages->execute([$slug]);
                foreach (($service['images'] ?? []) as $index => $image) {
                    $imageSave->execute([$slug, (string)($image['imageUrl'] ?? ''), (string)($image['altText'] ?? ''), (string)($image['caption'] ?? ''), (int)($image['sortOrder'] ?? $index + 1)]);
                }
            }
            $db->commit();
            respond(['ok' => true]);
        case 'reels':
        case 'reels.public':
            $where = $action === 'reels.public' ? 'WHERE is_published=1' : '';
            respond(['ok' => true, 'reels' => rowsAsRecords('social_reels', $where . ' ORDER BY sort_order')]);
        case 'reels.save':
            $save = $db->prepare('INSERT INTO social_reels (id, title, href, sort_order, is_published) VALUES (?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE title=VALUES(title), href=VALUES(href), sort_order=VALUES(sort_order), is_published=VALUES(is_published)');
            foreach (($input['reels'] ?? []) as $index => $reel) {
                $save->execute([(string)($reel['id'] ?? ''), (string)($reel['title'] ?? ''), (string)($reel['href'] ?? ''), (int)($reel['sortOrder'] ?? $index + 1), !empty($reel['isPublished']) ? 1 : 0]);
            }
            respond(['ok' => true]);
        case 'gallery':
        case 'gallery.public':
            $where = $action === 'gallery.public' ? 'WHERE is_published=1' : '';
            respond(['ok' => true, 'images' => rowsAsRecords('gallery_images', $where . ' ORDER BY sort_order')]);
        case 'gallery.save':
            $db->prepare('INSERT INTO gallery_images (id, title, location, image_url, alt_text, sort_order, is_featured, is_hero, is_published) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE title=VALUES(title), location=VALUES(location), image_url=VALUES(image_url), alt_text=VALUES(alt_text), sort_order=VALUES(sort_order), is_featured=VALUES(is_featured), is_hero=VALUES(is_hero), is_published=VALUES(is_published)')
                ->execute([(string)($input['id'] ?? ''), (string)($input['title'] ?? ''), (string)($input['location'] ?? ''), (string)($input['imageUrl'] ?? ''), (string)($input['altText'] ?? ''), (int)($input['sortOrder'] ?? 0), !empty($input['isFeatured']) ? 1 : 0, !empty($input['isHero']) ? 1 : 0, !empty($input['isPublished']) ? 1 : 0]);
            respond(['ok' => true]);
        case 'gallery.delete':
            $db->prepare('DELETE FROM gallery_images WHERE id=?')->execute([(string)($input['id'] ?? '')]);
            respond(['ok' => true]);
        case 'testimonials':
        case 'testimonials.public':
            $where = $action === 'testimonials.public' ? 'WHERE is_published=1' : '';
            respond(['ok' => true, 'testimonials' => rowsAsRecords('testimonials', $where . ' ORDER BY sort_order')]);
        case 'testimonials.save':
            $db->prepare('INSERT INTO testimonials (id, quote_text, client_name, rating, sort_order, is_published) VALUES (?, ?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE quote_text=VALUES(quote_text), client_name=VALUES(client_name), rating=VALUES(rating), sort_order=VALUES(sort_order), is_published=VALUES(is_published)')
                ->execute([(string)($input['id'] ?? ''), (string)($input['quote'] ?? ''), (string)($input['clientName'] ?? ''), max(1, min(5, (int)($input['rating'] ?? 5))), (int)($input['sortOrder'] ?? 0), !empty($input['isPublished']) ? 1 : 0]);
            respond(['ok' => true]);
        case 'testimonials.delete':
            $db->prepare('DELETE FROM testimonials WHERE id=?')->execute([(string)($input['id'] ?? '')]);
            respond(['ok' => true]);
        case 'help-products':
        case 'help-products.public':
            $publishedOnly = $action === 'help-products.public';
            $where = $publishedOnly
                ? 'WHERE p.code IS NOT NULL AND p.is_published=1 AND (h.is_published=1 OR h.is_published IS NULL)'
                : 'WHERE p.code IS NOT NULL';
            $rows = $db->query('SELECT p.code, p.slug, p.brand, p.name, p.description, p.is_published, p.created_at, p.updated_at, h.surface, h.headline, h.highlights, h.legacy_ids, h.how_to_use_image_url, h.how_to_use_image_alt, h.how_to_use_image_caption, h.how_to_use, h.safety_notes FROM products p LEFT JOIN product_help_info h ON h.product_code=p.code ' . $where . ' ORDER BY p.name')->fetchAll();
            $products = array_map(static fn(array $row): array => [
                'productCode' => $row['code'], 'slug' => $row['slug'], 'brand' => $row['brand'], 'name' => $row['name'],
                'description' => $row['description'] ?? '', 'surface' => $row['surface'] ?? '', 'headline' => $row['headline'] ?? '',
                'highlights' => json_decode($row['highlights'] ?: '[]', true) ?: [],
                'legacyIds' => json_decode($row['legacy_ids'] ?: '[]', true) ?: [],
                'howToUseImage' => ['src' => $row['how_to_use_image_url'] ?? '', 'alt' => $row['how_to_use_image_alt'] ?? '', 'caption' => $row['how_to_use_image_caption'] ?? ''],
                'howToUse' => json_decode($row['how_to_use'] ?: '[]', true) ?: [],
                'safetyNotes' => json_decode($row['safety_notes'] ?: '[]', true) ?: [],
                'isPublished' => (bool)$row['is_published'],
                'createdAt' => date(DATE_ATOM, strtotime($row['created_at'])),
                'updatedAt' => date(DATE_ATOM, strtotime($row['updated_at'])),
            ], $rows);
            respond(['ok' => true, 'products' => $products]);
        case 'help-products.save':
            $code = strtoupper(trim((string)($input['productCode'] ?? '')));
            if ($code === '') respond(['ok' => false, 'message' => 'Product code is required.'], 400);
            $db->beginTransaction();
            $db->prepare("INSERT INTO products (code, slug, name, brand, category, description, is_published) VALUES (?, ?, ?, ?, 'Professional Care', ?, ?) ON DUPLICATE KEY UPDATE slug=VALUES(slug), name=VALUES(name), brand=VALUES(brand), description=VALUES(description), is_published=VALUES(is_published)")
                ->execute([$code, (string)($input['slug'] ?? $code), (string)($input['name'] ?? $code), (string)($input['brand'] ?? 'TECHNOSHINE'), (string)($input['description'] ?? ''), !empty($input['isPublished']) ? 1 : 0]);
            $db->prepare('INSERT INTO product_help_info (product_code, surface, headline, highlights, legacy_ids, how_to_use_image_url, how_to_use_image_alt, how_to_use_image_caption, how_to_use, safety_notes, is_published) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE surface=VALUES(surface), headline=VALUES(headline), highlights=VALUES(highlights), legacy_ids=VALUES(legacy_ids), how_to_use_image_url=VALUES(how_to_use_image_url), how_to_use_image_alt=VALUES(how_to_use_image_alt), how_to_use_image_caption=VALUES(how_to_use_image_caption), how_to_use=VALUES(how_to_use), safety_notes=VALUES(safety_notes), is_published=VALUES(is_published)')
                ->execute([$code, (string)($input['surface'] ?? ''), (string)($input['headline'] ?? ''), json_encode($input['highlights'] ?? []), json_encode($input['legacyIds'] ?? []), (string)($input['howToUseImage']['src'] ?? ''), (string)($input['howToUseImage']['alt'] ?? ''), (string)($input['howToUseImage']['caption'] ?? ''), json_encode($input['howToUse'] ?? []), json_encode($input['safetyNotes'] ?? []), !empty($input['isPublished']) ? 1 : 0]);
            $db->commit();
            respond(['ok' => true]);
        case 'help-products.delete':
            $db->prepare('DELETE FROM products WHERE code=?')->execute([strtoupper((string)($input['productCode'] ?? ''))]);
            respond(['ok' => true]);
        case 'counts':
            $count = static fn(string $sql): int => (int)$db->query($sql)->fetchColumn();
            $counts = [
                'employees' => $count('SELECT COUNT(*) FROM employees WHERE deleted_at IS NULL'),
                'contentSections' => $count('SELECT COUNT(*) FROM content_sections'),
                'services' => $count('SELECT COUNT(*) FROM service_pages'),
                'reels' => $count('SELECT COUNT(*) FROM social_reels'),
                'galleryImages' => $count('SELECT COUNT(*) FROM gallery_images'),
                'testimonials' => $count('SELECT COUNT(*) FROM testimonials'),
                'liveVisitors' => $count('SELECT COUNT(*) FROM visitor_sessions WHERE last_seen_at >= DATE_SUB(NOW(), INTERVAL 5 MINUTE)'),
                'totalVisits' => $count('SELECT COUNT(DISTINCT visit_id) FROM visitor_events'),
                'pageViews' => $count("SELECT COUNT(*) FROM visitor_events WHERE event_type='page_view'"),
            ];
            foreach (['desktop', 'mobile', 'tablet', 'unknown'] as $device) {
                $counts[$device . 'Visits'] = $count("SELECT COUNT(DISTINCT visit_id) FROM visitor_events WHERE device_type=" . $db->quote($device));
            }
            respond(['ok' => true, 'counts' => $counts]);
        case 'services.upload-image':
            respond(['ok' => true, 'url' => saveImageUpload('services')]);
        case 'gallery.upload-image':
            respond(['ok' => true, 'url' => saveImageUpload('gallery')]);
        case 'content.upload-image':
            respond(['ok' => true, 'url' => saveImageUpload('content')]);
        default:
            respond(['ok' => false, 'message' => 'Unknown API action.'], 404);
    }
} catch (Throwable $error) {
    if ($db instanceof PDO && $db->inTransaction()) $db->rollBack();
    error_log('Admin API error: ' . $error->getMessage());
    respond(['ok' => false, 'message' => 'The server could not complete this request. Check the API and database logs.'], 500);
}
