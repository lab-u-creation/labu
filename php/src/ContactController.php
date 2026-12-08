<?php

declare(strict_types=1);

use PHPMailer\PHPMailer\PHPMailer;
use Psr\Http\Message\ResponseInterface;
use Psr\Http\Message\ServerRequestInterface;

final class ContactController
{
    public function submit(ServerRequestInterface $request, ResponseInterface $response): ResponseInterface
    {
        if (!$this->sameOrigin($request)) {
            return $this->json($response, 403, [
                'ok' => false,
                'message' => 'お問い合わせの送信を確認できませんでした。',
            ]);
        }

        if ($this->tooManyRequests($request)) {
            return $this->json($response, 429, [
                'ok' => false,
                'message' => '続けて送信されたため、現在お問い合わせを受け付けられません。少し時間をおいてからお試しください。',
            ]);
        }

        $contentLength = (int) ($request->getServerParams()['CONTENT_LENGTH'] ?? 0);
        if ($contentLength > 100000) {
            return $this->json($response, 413, [
                'ok' => false,
                'message' => '入力内容をご確認ください。',
            ]);
        }

        $payload = $request->getParsedBody();
        if (!is_array($payload)) {
            return $this->json($response, 400, [
                'ok' => false,
                'message' => '入力内容をご確認ください。',
            ]);
        }

        $catalog = require dirname(__DIR__) . '/config/services.php';
        $data = $this->normalize($payload);
        $errors = $this->validate($data, $catalog);
        if ($errors !== []) {
            return $this->json($response, 422, [
                'ok' => false,
                'message' => '入力内容をご確認ください。',
                'errors' => $errors,
            ]);
        }

        if ($data['website'] !== '' || !$this->plausibleTiming($data['started_at'])) {
            return $this->json($response, 422, [
                'ok' => false,
                'message' => 'お問い合わせの送信を確認できませんでした。',
            ]);
        }

        $mail = $this->mailConfig();
        if ($mail === null) {
            return $this->json($response, 503, [
                'ok' => false,
                'message' => '送信設定が未完了のため、お問い合わせを送信できませんでした。',
            ]);
        }

        $reference = $this->reference();
        try {
            $this->send($mail, $data, $catalog, $reference);
        } catch (Throwable $exception) {
            error_log('contact mail failed: ' . $exception->getMessage());
            return $this->json($response, 502, [
                'ok' => false,
                'message' => 'お問い合わせの送信を確認できませんでした。',
            ]);
        }

        return $this->json($response, 200, [
            'ok' => true,
            'reference' => $reference,
        ]);
    }

    private function normalize(array $payload): array
    {
        $text = static function (mixed $value): string {
            return is_string($value) ? trim($value) : '';
        };

        return [
            'company' => $text($payload['company'] ?? null),
            'department' => $text($payload['department'] ?? null),
            'name' => $text($payload['name'] ?? null),
            'email' => $text($payload['email'] ?? null),
            'phone' => $text($payload['phone'] ?? null),
            'business' => $text($payload['business'] ?? null),
            'service' => $text($payload['service'] ?? null),
            'inquiry_type' => $text($payload['inquiry_type'] ?? null),
            'message' => $text($payload['message'] ?? null),
            'privacy_accepted' => $payload['privacy_accepted'] === true,
            'website' => $text($payload['website'] ?? null),
            'started_at' => $text($payload['started_at'] ?? null),
        ];
    }

    private function validate(array $data, array $catalog): array
    {
        $errors = [];
        $length = static function (string $value): int {
            return function_exists('mb_strlen') ? mb_strlen($value, 'UTF-8') : strlen($value);
        };

        if (!isset($catalog['businesses'][$data['business']])) {
            $errors['business'] = 'ご相談の分野をお選びください。';
        }
        if ($data['service'] !== '') {
            $service = $catalog['services'][$data['service']] ?? null;
            if ($service === null || ($data['business'] !== 'general' && $service['business'] !== $data['business'])) {
                $errors['service'] = 'ご相談の分野に合うサービスをお選びください。';
            }
        }
        if (!isset($catalog['inquiry_types'][$data['inquiry_type']])) {
            $errors['inquiry_type'] = 'お問い合わせの種類をお選びください。';
        }
        if ($data['message'] === '') {
            $errors['message'] = 'お問い合わせ内容をご入力ください。';
        } elseif ($length($data['message']) > 6000) {
            $errors['message'] = 'お問い合わせ内容は6,000文字以内でご入力ください。';
        }
        if ($data['company'] === '') {
            $errors['company'] = '会社名・団体名をご入力ください。';
        } elseif ($length($data['company']) > 100) {
            $errors['company'] = '会社名・団体名は100文字以内でご入力ください。';
        }
        if ($length($data['department']) > 100) {
            $errors['department'] = '部署・役職は100文字以内でご入力ください。';
        }
        if ($data['name'] === '') {
            $errors['name'] = 'お名前をご入力ください。';
        } elseif ($length($data['name']) > 80) {
            $errors['name'] = 'お名前は80文字以内でご入力ください。';
        }
        if ($data['email'] === '' || $length($data['email']) > 254 || filter_var($data['email'], FILTER_VALIDATE_EMAIL) === false) {
            $errors['email'] = 'メールアドレスを正しくご入力ください。';
        }
        if ($data['phone'] !== '') {
            $digits = preg_replace('/\D/', '', $data['phone']) ?? '';
            if ($length($data['phone']) > 30 || !preg_match('/^[0-9+() .\\-ー−‐–]+$/u', $data['phone']) || strlen($digits) < 6) {
                $errors['phone'] = '電話番号を数字でご入力ください（ハイフン・国番号も使用できます）。';
            }
        }
        if ($data['privacy_accepted'] !== true) {
            $errors['privacy_accepted'] = '個人情報の取り扱いへの同意が必要です。';
        }

        return $errors;
    }

    private function plausibleTiming(string $startedAt): bool
    {
        $started = strtotime($startedAt);
        if ($started === false) {
            return false;
        }
        $elapsed = time() - $started;
        return $elapsed >= 2 && $elapsed <= 60 * 60 * 48;
    }

    private function sameOrigin(ServerRequestInterface $request): bool
    {
        $host = $request->getUri()->getHost();
        $origin = $request->getHeaderLine('Origin');
        if ($origin === '') {
            return true;
        }
        $originHost = parse_url($origin, PHP_URL_HOST);
        return is_string($originHost) && strcasecmp($originHost, $host) === 0;
    }

    private function tooManyRequests(ServerRequestInterface $request): bool
    {
        $ip = $request->getServerParams()['REMOTE_ADDR'] ?? 'unknown';
        $key = hash('sha256', 'labu-contact|' . $ip);
        $dir = sys_get_temp_dir() . '/labu-contact';
        if (!is_dir($dir) && !mkdir($dir, 0700, true) && !is_dir($dir)) {
            return false;
        }
        $file = $dir . '/' . $key;
        $now = time();
        $hits = [];
        $handle = fopen($file, 'c+');
        if ($handle === false) {
            return false;
        }
        try {
            if (!flock($handle, LOCK_EX)) {
                return false;
            }
            $raw = stream_get_contents($handle);
            if (is_string($raw) && $raw !== '') {
                $decoded = json_decode($raw, true);
                if (is_array($decoded)) {
                    $hits = array_values(array_filter($decoded, static fn ($time) => is_int($time) && $time > $now - 600));
                }
            }
            if (count($hits) >= 8) {
                return true;
            }
            $hits[] = $now;
            rewind($handle);
            ftruncate($handle, 0);
            fwrite($handle, json_encode($hits));
            return false;
        } finally {
            flock($handle, LOCK_UN);
            fclose($handle);
        }
    }

    private function mailConfig(): ?array
    {
        $host = getenv('MAIL_HOST') ?: '';
        $from = getenv('MAIL_FROM') ?: '';
        $to = getenv('MAIL_TO') ?: '';
        if ($host === '' || $from === '' || $to === '') {
            return null;
        }

        return [
            'host' => $host,
            'port' => (int) (getenv('MAIL_PORT') ?: 587),
            'username' => getenv('MAIL_USERNAME') ?: '',
            'password' => getenv('MAIL_PASSWORD') ?: '',
            'encryption' => getenv('MAIL_ENCRYPTION') ?: 'tls',
            'from' => $from,
            'fromName' => getenv('MAIL_FROM_NAME') ?: '株式会社LAB.U',
            'to' => $to,
        ];
    }

    private function send(array $mail, array $data, array $catalog, string $reference): void
    {
        $serviceLabel = $data['service'] === ''
            ? 'まだ決まっていない・まとめて相談したい'
            : $catalog['services'][$data['service']]['label'];
        $body = implode("\n", [
            '受付番号: ' . $reference,
            '会社名・団体名: ' . $data['company'],
            '部署・役職: ' . $data['department'],
            'お名前: ' . $data['name'],
            'メールアドレス: ' . $data['email'],
            '電話番号: ' . $data['phone'],
            'ご相談分野: ' . $catalog['businesses'][$data['business']],
            'サービス: ' . $serviceLabel,
            'お問い合わせ種類: ' . $catalog['inquiry_types'][$data['inquiry_type']],
            '',
            $data['message'],
        ]);

        $message = new PHPMailer(true);
        $message->CharSet = 'UTF-8';
        $message->isSMTP();
        $message->Host = $mail['host'];
        $message->Port = $mail['port'];
        $message->SMTPAuth = $mail['username'] !== '';
        $message->Username = $mail['username'];
        $message->Password = $mail['password'];
        if ($mail['encryption'] === 'tls') {
            $message->SMTPSecure = PHPMailer::ENCRYPTION_STARTTLS;
        } elseif ($mail['encryption'] === 'ssl') {
            $message->SMTPSecure = PHPMailer::ENCRYPTION_SMTPS;
        }
        $message->setFrom($mail['from'], $mail['fromName']);
        $message->addAddress($mail['to']);
        $message->addReplyTo($data['email'], str_replace(["\r", "\n"], '', $data['name']));
        $message->Subject = '【株式会社LAB.U】お問い合わせ ' . $reference;
        $message->Body = $body;
        $message->send();
    }

    private function reference(): string
    {
        return 'LU-' . date('Ymd-His') . '-' . strtoupper(bin2hex(random_bytes(2)));
    }

    private function json(ResponseInterface $response, int $status, array $payload): ResponseInterface
    {
        $response->getBody()->write(json_encode($payload, JSON_UNESCAPED_UNICODE));
        return $response
            ->withStatus($status)
            ->withHeader('Content-Type', 'application/json; charset=UTF-8');
    }
}
