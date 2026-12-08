<?php

declare(strict_types=1);

use Psr\Http\Message\ResponseInterface;
use Psr\Http\Message\ServerRequestInterface;
use Slim\Exception\HttpNotFoundException;
use Slim\Factory\AppFactory;

require __DIR__ . '/vendor/autoload.php';
require __DIR__ . '/src/ContactController.php';

ini_set('display_errors', '0');
date_default_timezone_set('Asia/Tokyo');

$app = AppFactory::create();
$app->addBodyParsingMiddleware();
$submit = [ContactController::class, 'submit'];
$app->post('/api/contact', $submit);
$app->post('/api/index.php', $submit);

$errorMiddleware = $app->addErrorMiddleware(false, true, true);
$errorMiddleware->setDefaultErrorHandler(static function (
    ServerRequestInterface $request,
    Throwable $exception
) use ($app): ResponseInterface {
    $status = $exception instanceof HttpNotFoundException ? 404 : 500;
    $response = $app->getResponseFactory()->createResponse($status);
    $response->getBody()->write(json_encode([
        'ok' => false,
        'message' => $status === 404 ? '受け付け先が見つかりません。' : 'お問い合わせの送信を確認できませんでした。',
    ], JSON_UNESCAPED_UNICODE));

    return $response->withHeader('Content-Type', 'application/json; charset=UTF-8');
});

$app->run();
